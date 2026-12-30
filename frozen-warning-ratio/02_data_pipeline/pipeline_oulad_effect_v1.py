# -*- coding: utf-8 -*-
"""
OULAD 泛化检查表 oulad_effect_v1。
不覆盖 oulad_v7。不对齐 video/chapter/homework。
行为组：content / quiz_vle / forum。分数组：CMA / TMA / exam。
五个特征保留后来的首次点击。分数只收到第 b+1 段结束。
考试只收规定日阶段在 1..b 的场次。规定日缺失的考试不估日期、不进表。
退课不进表。官方 Fail=1，Pass/Distinction=0。
"""
import os
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r'D:\Develop\Workshop\10_datasets\00_raw\oulad'
OUT = os.path.join(HERE, 'oulad_effect_v1')
SCRATCH = os.path.join(OUT, 'scratch')
import sys
sys.path.insert(0, HERE)
from pipeline_private_effect_v1 import (  # noqa: E402
    le_block, ls_block, lacc_block, rpi_block, cp_block, win_name,
)

K = 6
TS = (2, 3, 4, 5)
MIN_N, MIN_FAIL = 100, 10
CONTENT = {'resource', 'subpage', 'oucontent', 'url', 'page', 'homepage',
           'folder', 'sharedsubpage', 'dualpane'}
QUIZ = {'quiz', 'externalquiz', 'questionnaire', 'repeatactivity', 'htmlactivity'}
FORUM = {'forumng'}
FACTORS = ['LE', 'LS', 'LAcc', 'RPI', '完成率']


def log(s=''):
    print(s, flush=True)


def stage_of_date(d, length, k):
    if pd.isna(d):
        return k
    d = float(d)
    if d <= 0:
        return 1
    if d >= length:
        return k
    return min(int(d // (length / k)) + 1, k)


def edge(length, b):
    """第 b 段右端（天）。b=K 时为课长。"""
    return length * b / K


def factors_of(times):
    if times is None or times.shape[1] == 0:
        z = pd.Series(0.0, index=times.index if times is not None else [])
        return {f: z for f in FACTORS}
    return {
        'LE': le_block(times), 'LS': ls_block(times), 'LAcc': lacc_block(times),
        'RPI': rpi_block(times), '完成率': cp_block(times),
    }


def first_clicks():
    path = os.path.join(SCRATCH, 'first_click.csv')
    if os.path.exists(path):
        log('[OULAD] 复用 first_click.csv')
        return pd.read_csv(path)
    os.makedirs(SCRATCH, exist_ok=True)
    usecols = ['code_module', 'code_presentation', 'id_student', 'id_site', 'date']
    parts = []
    src = os.path.join(SRC, 'studentVle.csv')
    for i, chunk in enumerate(pd.read_csv(src, usecols=usecols, chunksize=2_000_000)):
        g = chunk.groupby(['code_module', 'code_presentation', 'id_student', 'id_site'],
                          as_index=False)['date'].min()
        parts.append(g)
        log(f'  chunk {i} -> {len(g)}')
    allg = pd.concat(parts, ignore_index=True)
    allg = allg.groupby(['code_module', 'code_presentation', 'id_student', 'id_site'],
                        as_index=False)['date'].min()
    allg.to_csv(path, index=False)
    log(f'[OULAD] first click 行 {len(allg)}')
    return allg


def score_stats(sub, users):
    """sub: rows of one student-item with date, score. users index."""
    n = pd.Series(0, index=users, dtype=int)
    mean = pd.Series(np.nan, index=users)
    mx = pd.Series(np.nan, index=users)
    last = pd.Series(np.nan, index=users)
    if sub is None or len(sub) == 0:
        return n, mean, mx, last
    for sid, grp in sub.groupby('id_student'):
        if sid not in n.index:
            continue
        n.at[sid] = int(len(grp))
        mean.at[sid] = float(grp['score'].mean())
        mx.at[sid] = float(grp['score'].max())
        last.at[sid] = float(grp.loc[grp['date'].idxmax(), 'score'])
    return n, mean, mx, last


def build_one(mp, length, clicks, sites, info, sa, assess):
    students = info.index
    clicks = clicks.merge(sites, on='id_site', how='inner')
    clicks = clicks[clicks['grp'].notna()]
    if clicks.empty or length <= 0:
        return None
    obj = clicks.groupby('id_site').agg(date=('date', 'min'), grp=('grp', 'first'))
    obj['stage'] = [stage_of_date(d, length, K) for d in obj['date']]
    groups = {}
    for g in ('content', 'quiz_vle', 'forum'):
        groups[g] = obj.index[obj['grp'] == g].tolist()
    active = [g for g, cols in groups.items() if cols]
    piv = clicks.pivot_table(index='id_student', columns='id_site', values='date', aggfunc='min')
    piv = piv.reindex(students)

    # 评估：CMA/TMA 按最早提交划段；考试用规定日，缺失则丢弃
    sa = sa.merge(assess[['id_assessment', 'assessment_type', 'date']],
                  on='id_assessment', how='inner')
    sa = sa[sa['score'].notna() & sa['date_submitted'].notna()]
    item_stage = {}
    for aid, grp in sa.groupby('id_assessment'):
        typ = grp['assessment_type'].iloc[0]
        if typ == 'Exam':
            due = grp['date'].iloc[0]
            if pd.isna(due):
                continue
            item_stage[aid] = ('exam', stage_of_date(due, length, K))
        elif typ in ('CMA', 'TMA'):
            item_stage[aid] = (typ.lower(), stage_of_date(grp['date_submitted'].min(), length, K))
    frames = {}
    for a in range(1, 6):
        for b in range(a, 6):
            blocks, weights = {}, {}
            out = pd.DataFrame(index=students)
            for g in active:
                cols = [c for c in groups[g] if a <= int(obj.at[c, 'stage']) <= b]
                sub = piv.reindex(columns=cols) if cols else pd.DataFrame(index=students)
                blocks[g] = factors_of(sub)
                weights[g] = len(cols)
                for f in FACTORS:
                    out[f'{f}_{g}'] = blocks[g][f]
            if active:
                out['LE_all'] = sum(blocks[g]['LE'] for g in active) / len(active)
                out['LS_all'] = sum(blocks[g]['LS'] for g in active) / len(active)
                out['LAcc_all'] = sum(blocks[g]['LAcc'] for g in active) / len(active)
                out['RPI_all'] = sum(blocks[g]['RPI'] for g in active) / len(active)
                wsum = sum(weights.values())
                out['完成率_all'] = (sum(blocks[g]['完成率'] * weights[g] for g in active) / wsum
                                    if wsum else 0.0)
            cut = edge(length, min(b + 1, K))
            for typ, stem in (('cma', 'SC_cma'), ('tma', 'SC_tma')):
                ids = [i for i, (t, st) in item_stage.items() if t == typ and a <= st <= b]
                use = sa[sa['id_assessment'].isin(ids) & (sa['date_submitted'] < cut)]
                n, mean, mx, last = score_stats(use, students)
                # 该课如果完全没有这种评估，不建列
                if any(t == typ for t, _st in item_stage.values()):
                    out[f'{stem}_n'] = n
                    out[f'{stem}_mean'] = mean
                    out[f'{stem}_max'] = mx
                    out[f'{stem}_last'] = last
            exam_ids = [i for i, (t, st) in item_stage.items() if t == 'exam' and 1 <= st <= b]
            if any(t == 'exam' for t, _st in item_stage.values()):
                use = sa[sa['id_assessment'].isin(exam_ids)]
                n, mean, mx, last = score_stats(use, students)
                out['SC_exam_n'] = n
                out['SC_exam_mean'] = mean
                out['SC_exam_max'] = mx
                out['SC_exam_last'] = last
            out['label_F'] = info['label_F'].astype(int)
            out.index.name = 'SID'
            frames[(a, b)] = out
            path = os.path.join(OUT, 'stages', mp, f'Jieduan{win_name(a, b)}.csv')
            os.makedirs(os.path.dirname(path), exist_ok=True)
            out.to_csv(path, encoding='utf-8-sig')
    feat_cols = [c for c in frames[(1, 1)].columns if c != 'label_F']
    for T in TS:
        parts = []
        for a in range(1, T + 1):
            for b2 in range(a, T + 1):
                f = frames[(a, b2)].drop(columns=['label_F'])
                f.columns = [f'{c}__w{win_name(a, b2)}' for c in f.columns]
                parts.append(f)
        uni = parts[0].join(parts[1:], how='outer')
        bcs = {}
        for i in range(1, T):
            for c in feat_cols:
                bcs[f'BCS_{c}__s{i}{i+1}'] = (
                    frames[(i + 1, i + 1)][c].to_numpy(dtype=float)
                    - frames[(i, i)][c].to_numpy(dtype=float))
        uni = pd.concat([uni, pd.DataFrame(bcs, index=uni.index)], axis=1)
        uni['label_F'] = frames[(1, 1)]['label_F']
        uni.index.name = 'SID'
        path = os.path.join(OUT, 'unified', 'K6', f'K6_T{T}_{mp}.csv')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        uni.to_csv(path, encoding='utf-8-sig')
    return {
        'n': len(students),
        'n_fail': int(info['label_F'].sum()),
        'groups': {g: len(v) for g, v in groups.items()},
        'n_score_items': len(item_stage),
        'frames': frames,
        'obj': obj,
        'piv': piv,
        'sa': sa,
        'item_stage': item_stage,
        'length': length,
    }


def audit(built):
    lines = []
    ok = True

    def fail(msg):
        nonlocal ok
        ok = False
        lines.append('FAIL ' + msg)

    if not built:
        fail('无 presentation')
    for mp, info in built.items():
        df = info['frames'][(1, 2)]
        bad = [c for c in df.columns if 'video' in c or 'chapter' in c or 'homework' in c
               or c.startswith(('EX_', 'KS_', 'KT'))]
        if bad:
            fail(f'{mp} 禁入列 {bad[:6]}')
        if info['n_fail'] < MIN_FAIL or info['n'] < MIN_N:
            fail(f'{mp} 门槛 n={info["n"]} fail={info["n_fail"]}')
        # 考试：b=2 不得包含阶段>2
        late_exam = [i for i, (t, st) in info['item_stage'].items() if t == 'exam' and st > 2]
        if late_exam and 'SC_exam_n' in df.columns:
            # 这些场次的提交不应抬高 b=2 的次数。重算。
            use = info['sa'][info['sa']['id_assessment'].isin(
                [i for i, (t, st) in info['item_stage'].items() if t == 'exam' and st <= 2])]
            n = use.groupby('id_student').size().reindex(df.index).fillna(0)
            if np.nanmax(np.abs(n.to_numpy() - df['SC_exam_n'].to_numpy())) > 1e-6:
                fail(f'{mp} 考试次数与阶段 1–2 不一致')
        # 完成率含全部真实点击
        obj = info['obj']
        cols = [i for i in obj.index if obj.at[i, 'grp'] == 'content'
                and 1 <= int(obj.at[i, 'stage']) <= 2]
        if cols and '完成率_content' in df.columns:
            cp = info['piv'].reindex(columns=cols).notna().mean(axis=1)
            err = float(np.nanmax(np.abs(cp.fillna(0).to_numpy() - df['完成率_content'].to_numpy())))
            if err > 1e-6:
                fail(f'{mp} content 完成率误差 {err}')
        # 次数 0 则分数为空
        for stem in ('SC_cma', 'SC_tma', 'SC_exam'):
            if f'{stem}_n' not in df.columns:
                continue
            z = df[f'{stem}_n'] == 0
            if z.any() and df.loc[z, [f'{stem}_mean', f'{stem}_max', f'{stem}_last']].notna().any().any():
                fail(f'{mp} {stem} 次数 0 但分数非空')
    if ok:
        lines.append('PASS 原生列名、完成率、考试阶段、空分数')
    lines.append('OVERALL ' + ('PASS' if ok else 'FAIL'))
    os.makedirs(os.path.join(OUT, 'audit'), exist_ok=True)
    with open(os.path.join(OUT, 'audit', 'gates.txt'), 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(lines) + '\n')
        for mp, info in built.items():
            fh.write(f"{mp} n={info['n']} fail={info['n_fail']} "
                     f"groups={info['groups']} scores={info['n_score_items']}\n")
    log('\n'.join(lines))
    return ok


def main():
    info = pd.read_csv(os.path.join(SRC, 'studentInfo.csv'))
    courses = pd.read_csv(os.path.join(SRC, 'courses.csv'))
    vle = pd.read_csv(os.path.join(SRC, 'vle.csv'), usecols=['id_site', 'activity_type'])
    vle['grp'] = np.where(vle['activity_type'].isin(CONTENT), 'content',
                          np.where(vle['activity_type'].isin(QUIZ), 'quiz_vle',
                                   np.where(vle['activity_type'].isin(FORUM), 'forum', None)))
    sites = vle.dropna(subset=['grp'])[['id_site', 'grp']]
    assess = pd.read_csv(os.path.join(SRC, 'assessments.csv'))
    assess['date'] = pd.to_numeric(assess['date'], errors='coerce')
    sa = pd.read_csv(os.path.join(SRC, 'studentAssessment.csv'))
    sa['score'] = pd.to_numeric(sa['score'], errors='coerce')
    sa['date_submitted'] = pd.to_numeric(sa['date_submitted'], errors='coerce')
    clicks = first_clicks()
    built = {}
    for (mod, pres), g in info.groupby(['code_module', 'code_presentation']):
        mp = f'{mod}_{pres}'
        keep = g[g['final_result'] != 'Withdrawn']
        n_fail = int((keep['final_result'] == 'Fail').sum())
        if len(keep) < MIN_N or n_fail < MIN_FAIL:
            log(f'[skip] {mp} n={len(keep)} fail={n_fail}')
            continue
        length = int(courses[(courses.code_module == mod) &
                             (courses.code_presentation == pres)]
                     ['module_presentation_length'].iloc[0])
        lab = keep.set_index('id_student')
        lab['label_F'] = (lab['final_result'] == 'Fail').astype(int)
        sub_c = clicks[(clicks.code_module == mod) & (clicks.code_presentation == pres)]
        sub_a = assess[(assess.code_module == mod) & (assess.code_presentation == pres)]
        sub_s = sa[sa['id_assessment'].isin(sub_a['id_assessment'])]
        sub_s = sub_s[sub_s['id_student'].isin(lab.index)]
        log(f'[OULAD effect] {mp} n={len(lab)} fail={n_fail} len={length}')
        info_b = build_one(mp, length, sub_c, sites, lab, sub_s, sub_a)
        if info_b:
            built[mp] = info_b
    ok = audit(built)
    if not ok:
        raise SystemExit(2)


if __name__ == '__main__':
    main()
