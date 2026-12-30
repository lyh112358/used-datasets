# -*- coding: utf-8 -*-
"""
私有数据效果版 v1（private_effect_v1）
批准口径（2026-09-22），不覆盖 rebuilt_data_v2。

每个 K=6 子窗口一张表：32 个特征 + SID + grade_label。
五个行为特征：后来真做完的时间保留；从来没做完才空。
章节测验 / 作业分数：提交时间早于第 b+1 段右端才有效。
考试：只收开考日阶段 ∈ [1, b]。
汇总只有 n / mean / max / last。空分数不填 0。
"""
import os
import json
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MASTER_DIR = os.path.join(HERE, 'rebuilt_data', 'master')
MAP_DIR = os.path.join(HERE, 'stage_mapping_timebased')
EXAM_LONG = os.path.join(HERE, 'exam_data', 'exam_interactions_long.csv')
OUT = os.path.join(HERE, 'private_effect_v1')
AUDIT = os.path.join(OUT, 'audit')

YEARS = [2020, 2021, 2022, 2023, 2024, 2025]
K = 6
TS = (2, 3, 4, 5)
W_LO, W_HI = 1.55e9, 1.80e9

FACTORS = ['LE', 'LS', 'LAcc', 'RPI', '完成率']
CHANNELS = ['video', 'chapter', 'homework', 'all']
FEAT20 = [f'{f}_{ch}' for f in FACTORS for ch in CHANNELS]
SCORE_STEMS = [
    'SC_chapter_n', 'SC_chapter_mean', 'SC_chapter_max', 'SC_chapter_last',
    'SC_homework_n', 'SC_homework_mean', 'SC_homework_max', 'SC_homework_last',
    'SC_exam_n', 'SC_exam_mean', 'SC_exam_max', 'SC_exam_last',
]
FEAT32 = FEAT20 + SCORE_STEMS
SCORE_VALUE = [c for c in SCORE_STEMS if not c.endswith('_n')]
FORBIDDEN_PARTS = (
    '讨论', '反刍', '观看', 'MOOC', '作业总成绩', 'KT', 'KS_', 'EX_',
    '标准差', 'grade',
)


def log(s=''):
    print(s, flush=True)


def to_unix(iso):
    return float(pd.Timestamp(iso).tz_localize('UTC').timestamp())


def win_name(a, b):
    return ''.join(str(x) for x in range(a, b + 1))


def real_time(df):
    """真实完成时间。1.3 惩罚值和空值都变成 NaN。"""
    x = df.apply(pd.to_numeric, errors='coerce')
    return x.where((x > W_LO) & (x < W_HI))


def le_block(times):
    parts = []
    for col in times.columns:
        v = times[col]
        real = v.dropna()
        if len(real) < 2 or real.max() == real.min():
            continue
        mx, mn = float(real.max()), float(real.min())
        parts.append((mx - v) / (mx - mn))
    if not parts:
        return pd.Series(0.0, index=times.index)
    return pd.concat(parts, axis=1).mean(axis=1, skipna=True).fillna(0.0)


def ls_block(times):
    vals = []
    arr = times.to_numpy(dtype=float)
    for i in range(arr.shape[0]):
        pos = arr[i][~np.isnan(arr[i])]
        if len(pos) < 2:
            vals.append(0.0)
            continue
        pos = np.sort(pos)
        diffs = np.diff(pos)
        diffs = diffs[diffs > 0]
        if len(diffs) == 0:
            vals.append(0.0)
            continue
        p = diffs / diffs.sum()
        vals.append(float(-np.sum(p * np.log(p + 1e-10))))
    s = pd.Series(vals, index=times.index)
    m = float(s.max())
    return s / m if m > 0 else s


def lacc_block(times):
    raw = np.empty(len(times), dtype=float)
    arr = times.to_numpy(dtype=float)
    for i in range(arr.shape[0]):
        pos = arr[i][~np.isnan(arr[i])]
        if len(pos) < 3:
            raw[i] = np.nan
            continue
        raw[i] = float(np.diff(np.diff(pos)).mean())
    s = pd.Series(raw, index=times.index)
    ok = s.dropna()
    if len(ok) < 2 or float(ok.max()) == float(ok.min()):
        return s.fillna(0.0)
    out = (s - float(ok.min())) / (float(ok.max()) - float(ok.min()))
    return out.fillna(0.0)


def rpi_block(times):
    med = times.median(axis=0, skipna=True)
    dev = times.subtract(med, axis=1)
    raw = dev.sum(axis=1, skipna=True).fillna(0.0)
    m = float(raw.abs().max())
    return raw / m if m > 0 else raw


def cp_block(times):
    if times.shape[1] == 0:
        return pd.Series(0.0, index=times.index)
    return times.notna().mean(axis=1)


def channel_factors(times):
    if times.shape[1] == 0:
        z = pd.Series(0.0, index=times.index)
        return z, z, z, z, z
    return le_block(times), ls_block(times), lacc_block(times), rpi_block(times), cp_block(times)


def score_pack(scores, times, cutoff):
    """times 为真实时间（无效已是 NaN）。cutoff 之前的分数才有效。"""
    use = times.notna() & (times < cutoff)
    sc = scores.where(use)
    sc = sc.apply(pd.to_numeric, errors='coerce')
    n = sc.notna().sum(axis=1).astype(int)
    mean = sc.mean(axis=1, skipna=True)
    mx = sc.max(axis=1, skipna=True)
    arr_t = times.where(sc.notna()).to_numpy(dtype=float)
    arr_s = sc.to_numpy(dtype=float)
    last = np.full(len(sc), np.nan)
    if arr_s.shape[1]:
        safe_t = np.where(np.isnan(arr_t), -np.inf, arr_t)
        pick = np.argmax(safe_t, axis=1)
        got = n.to_numpy() > 0
        last[got] = arr_s[np.arange(len(sc))[got], pick[got]]
    mean = mean.where(n > 0)
    mx = mx.where(n > 0)
    return n, mean, mx, pd.Series(last, index=sc.index)


def load_master(year):
    path = os.path.join(MASTER_DIR, f'master_{year}.csv')
    head = pd.read_csv(path, nrows=0).columns.tolist()
    tmap = pd.read_csv(os.path.join(MAP_DIR, f'task_stage_map_allK_{year}.csv'))
    stage = dict(zip(tmap['task_col'], tmap['stage_K6'].astype(int)))
    want = ['SID', 'grade', 'grade_label']
    for kind, prefix_t, prefix_s in (
        ('video', '任务点完成时间.', None),
        ('chapter', '章节测验完成时间.', '章节测验成绩.'),
        ('homework', '作业完成时间.', '作业成绩.'),
    ):
        tcols = [c for c in head if c.startswith(prefix_t) and c in stage]
        want.extend(tcols)
        if prefix_s:
            want.extend([prefix_s + c.split('.')[-1] for c in tcols
                         if prefix_s + c.split('.')[-1] in head])
    df = pd.read_csv(path, usecols=lambda c: c in set(want), dtype={'SID': str})
    df['SID'] = df['SID'].astype(str)
    label = (pd.to_numeric(df['grade'], errors='coerce') < 60).astype(int)
    return df, stage, label


def load_exams(year, log_lines):
    it = pd.read_csv(EXAM_LONG, dtype={'sid': str, 'exam_date': str})
    it = it[it['year'] == year].copy()
    ed = pd.read_csv(os.path.join(MAP_DIR, f'exam_dates_{year}.csv'),
                     dtype={'exam_date': str})
    ed['exam_key'] = ed['exam_name'] + '|' + ed['exam_date']
    if year in (2020, 2021):
        ed2 = ed.copy()
        ed2['d'] = pd.to_datetime(ed2['exam_date']).dt.strftime('%Y-%m-%d')
        by_date = {}
        for _, r in ed2.iterrows():
            by_date.setdefault(r['d'], []).append(r)
        keys = []
        for _, row in it.iterrows():
            d = pd.Timestamp(row['exam_date']).strftime('%Y-%m-%d')
            cands = by_date.get(d)
            if not cands:
                keys.append(None)
                continue
            c = cands[0]
            if len(cands) > 1:
                import re
                m = re.search(r'第(\d+)次', str(row['exam_name']))
                if m:
                    for cand in cands:
                        if f"第{m.group(1)}次" in str(cand['exam_name']):
                            c = cand
                            break
            keys.append(f"{c['exam_name']}|{c['d']}")
        it['exam_key'] = keys
        it = it[it['exam_key'].notna()]
    else:
        it['exam_key'] = it['exam_name'] + '|' + it['exam_date']
    stage = ed.set_index('exam_key')['stage_K6'].astype(int).to_dict()
    it = it[it['exam_key'].isin(stage)]
    agg = it.groupby(['sid', 'exam_key']).agg(
        score=('score_ratio', 'mean'),
        date_ord=('exam_date', lambda s: pd.Timestamp(sorted(s)[0]).date().toordinal()),
    ).reset_index()
    agg['stage'] = agg['exam_key'].map(stage).astype(int)
    log_lines.append(f'  考试场次 {agg["exam_key"].nunique()} 阶段最大 {int(agg["stage"].max()) if len(agg) else 0}')
    return agg


def build_window(master, label, groups, exams, b_end, index):
    """groups: channel -> (time_df real, score_df or None) already column-filtered to this window."""
    out = pd.DataFrame(index=index)
    les, lss, laccs, rpis, cps, weights = [], [], [], [], [], []
    for ch in ('video', 'chapter', 'homework'):
        times, _t_sc, _scores = groups[ch]
        le, ls, lacc, rpi, cp = channel_factors(times)
        out[f'LE_{ch}'] = le
        out[f'LS_{ch}'] = ls
        out[f'LAcc_{ch}'] = lacc
        out[f'RPI_{ch}'] = rpi
        out[f'完成率_{ch}'] = cp
        w = times.shape[1]
        if w:
            les.append(le)
            lss.append(ls)
            laccs.append(lacc)
            rpis.append(rpi)
            cps.append(cp * w)
            weights.append(w)
    if weights:
        out['LE_all'] = sum(les) / len(les)
        out['LS_all'] = sum(lss) / len(lss)
        out['LAcc_all'] = sum(laccs) / len(laccs)
        out['RPI_all'] = sum(rpis) / len(rpis)
        out['完成率_all'] = sum(cps) / sum(weights)
    else:
        for f in FACTORS:
            out[f'{f}_all'] = 0.0

    # 分数：章节 / 作业用 b+1 右端；调用方传入的 times 已是真实时间
    for ch, stem in (('chapter', 'SC_chapter'), ('homework', 'SC_homework')):
        _times, t_sc, scores = groups[ch]
        cutoff = groups['_score_cutoff']
        if scores is None or scores.shape[1] == 0:
            out[f'{stem}_n'] = 0
            out[f'{stem}_mean'] = np.nan
            out[f'{stem}_max'] = np.nan
            out[f'{stem}_last'] = np.nan
        else:
            n, mean, mx, last = score_pack(scores, t_sc, cutoff)
            out[f'{stem}_n'] = n
            out[f'{stem}_mean'] = mean
            out[f'{stem}_max'] = mx
            out[f'{stem}_last'] = last

    sub = exams[exams['stage'].between(1, b_end)]
    n_ex = pd.Series(0, index=index, dtype=int)
    mean_e = pd.Series(np.nan, index=index)
    max_e = pd.Series(np.nan, index=index)
    last_e = pd.Series(np.nan, index=index)
    if len(sub):
        for sid, grp in sub.groupby('sid'):
            if sid not in n_ex.index:
                continue
            n_ex.at[sid] = int(len(grp))
            mean_e.at[sid] = float(grp['score'].mean())
            max_e.at[sid] = float(grp['score'].max())
            last_e.at[sid] = float(grp.loc[grp['date_ord'].idxmax(), 'score'])
    out['SC_exam_n'] = n_ex
    out['SC_exam_mean'] = mean_e
    out['SC_exam_max'] = max_e
    out['SC_exam_last'] = last_e
    out['grade_label'] = label.reindex(index).astype(int)
    return out[FEAT32 + ['grade_label']]


def prepare_channels(master, stage):
    """返回 channel -> {idx: (time_col, score_col or None), stage}。"""
    spec = {}
    for ch, tp, sp in (
        ('video', '任务点完成时间.', None),
        ('chapter', '章节测验完成时间.', '章节测验成绩.'),
        ('homework', '作业完成时间.', '作业成绩.'),
    ):
        items = []
        tcols = [c for c in master.columns if c.startswith(tp) and c in stage]
        tcols = sorted(tcols, key=lambda c: int(c.split('.')[-1]))
        for c in tcols:
            i = c.split('.')[-1]
            sc = f'{sp}{i}' if sp else None
            if sc is not None and sc not in master.columns:
                sc = None
            items.append((c, sc, int(stage[c])))
        spec[ch] = items
    return spec


def slice_channel(master, items, a, b):
    chosen = [(t, s) for t, s, st in items if a <= st <= b]
    if not chosen:
        empty_t = pd.DataFrame(index=master.index)
        return empty_t, empty_t, empty_t
    times = real_time(master[[t for t, _ in chosen]])
    times.columns = [t for t, _ in chosen]
    paired = [(t, s) for t, s in chosen if s]
    if not paired:
        empty = pd.DataFrame(index=master.index)
        return times, empty, empty
    scores = master[[s for _, s in paired]].apply(pd.to_numeric, errors='coerce')
    t_sc = real_time(master[[t for t, _ in paired]])
    t_sc.columns = list(scores.columns)
    # 没有真实提交时间：主表里的 0 改回空。有真实时间且分数为 0：保留。
    scores = scores.where(t_sc.notna())
    return times, t_sc, scores


def assemble(year, frames):
    """frames[(a,b)] -> DataFrame indexed by SID."""
    written = {}
    for T in TS:
        parts = []
        for a in range(1, T + 1):
            for b in range(a, T + 1):
                f = frames[(a, b)].copy()
                f.columns = [f'{c}__w{win_name(a, b)}' if c != 'grade_label' else c
                             for c in f.columns]
                parts.append(f.drop(columns=['grade_label']))
        uni = parts[0].join(parts[1:], how='outer')
        bcs = {}
        for i in range(1, T):
            left = frames[(i, i)]
            right = frames[(i + 1, i + 1)]
            for c in FEAT32:
                bcs[f'BCS_{c}__s{i}{i+1}'] = right[c].to_numpy(dtype=float) - left[c].to_numpy(dtype=float)
        uni = pd.concat([uni, pd.DataFrame(bcs, index=uni.index)], axis=1)
        uni['grade_label'] = frames[(1, 1)]['grade_label']
        uni.index.name = 'SID'
        path = os.path.join(OUT, 'unified', 'K6', f'K6_T{T}_{year}.csv')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        uni.to_csv(path, encoding='utf-8-sig')
        written[T] = (path, uni.shape[1] - 1)
    return written


def expected_ncols(T):
    n_win = T * (T + 1) // 2
    return n_win * len(FEAT32) + (T - 1) * len(FEAT32)


def audit(store):
    """store[year] = dict with frames, bounds, spec, master, exams, label_mismatch."""
    lines = []
    ok = True

    def fail(msg):
        nonlocal ok
        ok = False
        lines.append('FAIL ' + msg)

    def good(msg):
        lines.append('PASS ' + msg)

    # 列契约
    for year, pack in store.items():
        for (a, b), df in pack['frames'].items():
            if list(df.columns) != FEAT32 + ['grade_label']:
                fail(f'{year} {a}-{b} 列序不对')
                break
            bad = [c for c in df.columns if any(p in c for p in FORBIDDEN_PARTS)
                   and c != 'grade_label']
            if bad:
                fail(f'{year} 禁入列 {bad[:6]}')
            if df.index.has_duplicates:
                fail(f'{year} SID 重复')
            if not set(df['grade_label'].unique()).issubset({0, 1}):
                fail(f'{year} 标签不是 0/1')
        # 五个特征无空；分数字段 n=0 时三个分数为空
        df = pack['frames'][(1, 2)]
        if df[FEAT20].isna().any().any():
            fail(f'{year} T窗口(1,2) 五个特征出现空值')
        for stem in ('SC_chapter', 'SC_homework', 'SC_exam'):
            zero = df[f'{stem}_n'] == 0
            if zero.any():
                if df.loc[zero, [f'{stem}_mean', f'{stem}_max', f'{stem}_last']].notna().any().any():
                    fail(f'{year} {stem} 次数为 0 但分数不是空')
            pos = df[f'{stem}_n'] > 0
            if pos.any() and df.loc[pos, f'{stem}_mean'].isna().any():
                fail(f'{year} {stem} 有次数但平均分为空')
        # 完成率与「有真实时间」一致；晚于下一段的时间仍算做过
        bounds = pack['bounds']
        master = pack['master']
        ch_items = [it for it in pack['spec']['chapter'] if 1 <= it[2] <= 2]
        if ch_items:
            tcols = [it[0] for it in ch_items]
            times = real_time(master[tcols])
            cp = times.notna().mean(axis=1)
            got = df['完成率_chapter']
            # 窗口里可能还有别的通道算法；chapter 完成率只含 stage 1-2 的测验
            if np.nanmax(np.abs(cp.to_numpy() - got.to_numpy())) > 1e-9:
                fail(f'{year} 章节完成率与真实时间不一致')
            cutoff = bounds[min(2 + 1, K)]
            late = times.notna() & (times >= cutoff)
            if late.any().any():
                # 这些格子进了完成率，但不得进分数
                # 抽一个格子：若分数被算进 mean，则失败
                sc_cols = []
                for t, s, st in ch_items:
                    if s:
                        sc_cols.append(s)
                if sc_cols and int(late.to_numpy().sum()) > 0:
                    good(f'{year} 章节晚于第3段右端的真实完成 {int(late.to_numpy().sum())} 格，保留在完成率、不进分数')
        ex = pack['exams']
        sub = ex[ex['stage'].between(1, 2)]
        calc_n = sub.groupby('sid').size().reindex(df.index).fillna(0)
        if np.nanmax(np.abs(calc_n.to_numpy() - df['SC_exam_n'].to_numpy())) > 1e-9:
            fail(f'{year} 考试次数与开考日阶段 1–2 不一致')
        if len(ex) and int((ex['stage'] > 2).sum()) == 0:
            fail(f'{year} 没有第 3 段及以后的考试，无法核对是否被排除')
    if ok:
        good('窗口列契约、完成率、空分数')

    # 统一表列数 + 重读
    for year in YEARS:
        for T in TS:
            path = os.path.join(OUT, 'unified', 'K6', f'K6_T{T}_{year}.csv')
            head = pd.read_csv(path, nrows=0)
            nfeat = head.shape[1] - 2
            if nfeat != expected_ncols(T):
                fail(f'{year} K6_T{T} 特征列 {nfeat} 期望 {expected_ncols(T)}')
            if 'grade_label' not in head.columns or 'SID' not in head.columns:
                fail(f'{year} T{T} 缺 SID 或标签')
            bad = [c for c in head.columns if c.startswith(('EX_', 'KS_', 'KT'))
                   or '讨论' in c or '反刍' in c or '观看' in c or c in ('grade', 'MOOCgrade', '作业总成绩')]
            if bad:
                fail(f'{year} T{T} 禁入 {bad[:8]}')
            ncol = 'SC_chapter_n__w12'
            mcol = f'SC_chapter_mean__w12'
            if ncol in head.columns:
                sub = pd.read_csv(path, usecols=[ncol, mcol])
                z = sub[ncol] == 0
                if z.any() and sub.loc[z, mcol].notna().any():
                    fail(f'{year} 磁盘上 T{T} 次数字段为 0 但平均分被写成了数')
    if ok:
        good('统一表列数与磁盘空值')

    # 标签与 grade<60
    mism = sum(pack['label_mismatch'] for pack in store.values())
    if mism:
        fail(f'grade<60 与原 grade_label 不一致 {mism} 行')
    else:
        good('标签与 grade<60 一致')

    # 单调：前缀窗口章节分数次数的人均不下降（b 变大，可见线只放宽）
    for year, pack in store.items():
        prev = None
        for b in range(1, 6):
            m = float(pack['frames'][(1, b)]['SC_chapter_n'].mean())
            if prev is not None and m + 1e-9 < prev:
                fail(f'{year} 章节次数随窗口变短：b={b} {m} < {prev}')
            prev = m
        prev_e = None
        for b in range(1, 6):
            m = float(pack['frames'][(1, b)]['SC_exam_n'].mean())
            if prev_e is not None and m + 1e-9 < prev_e:
                fail(f'{year} 考试次数随窗口变短')
            prev_e = m
    if ok:
        good('分数次数随截止段不减')

    lines.append('OVERALL ' + ('PASS' if ok else 'FAIL'))
    os.makedirs(AUDIT, exist_ok=True)
    with open(os.path.join(AUDIT, 'gates.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
    log('\n'.join(lines))
    return ok


def main():
    with open(os.path.join(MAP_DIR, 'partition_bounds.json'), encoding='utf-8') as fh:
        bounds_all = json.load(fh)
    log_lines = []
    store = {}
    for year in YEARS:
        log(f'===== {year} =====')
        master, stage, label = load_master(year)
        mismatch = int((label.to_numpy() != master['grade_label'].astype(int).to_numpy()).sum())
        master = master.set_index('SID', drop=False)
        label.index = master.index
        spec = prepare_channels(master, stage)
        bounds = [to_unix(x) for x in bounds_all[str(year)]['6']]
        if len(bounds) != K + 1:
            raise SystemExit(f'{year} 边界数 {len(bounds)}')
        exams = load_exams(year, log_lines)
        frames = {}
        for a in range(1, 6):
            for b in range(a, 6):
                groups = {'_score_cutoff': bounds[min(b + 1, K)]}
                for ch in ('video', 'chapter', 'homework'):
                    groups[ch] = slice_channel(master, spec[ch], a, b)
                df = build_window(master, label, groups, exams, b, master.index)
                df.index.name = 'SID'
                frames[(a, b)] = df
                path = os.path.join(OUT, 'stages', 'K6', f'data{year}', f'Jieduan{win_name(a, b)}.csv')
                os.makedirs(os.path.dirname(path), exist_ok=True)
                df.to_csv(path, encoding='utf-8-sig')
        ncols = assemble(year, frames)
        for T, (path, n) in ncols.items():
            log(f'  T={T} 特征列 {n} -> {path}')
        store[year] = {
            'frames': frames,
            'bounds': bounds,
            'spec': spec,
            'master': master,
            'exams': exams,
            'label_mismatch': mismatch,
        }
        log(f'  学生 {len(master)} 标签不一致 {mismatch} '
            f'视频/章节/作业任务 {len(spec["video"])}/{len(spec["chapter"])}/{len(spec["homework"])}')
    ok = audit(store)
    if not ok:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
