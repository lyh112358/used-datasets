# -*- coding: utf-8 -*-
"""
Step 2: 时间驱动阶段特征构建（最终版）
=========================================
输入：
  rebuilt_data/master/master_{year}.csv                    （Step1全量原始特征）
  stage_mapping_timebased/task_stage_map_allK_{year}.csv   （Step1时间归属映射）
输出：
  rebuilt_data_v2/stages/K{K}/data{year}/Jieduan{win}.csv
  - K∈{2..8}，每K生成全部连续子窗口（单段/相邻对/.../全前缀，共K(K+1)/2个）
  - 窗口[a,b]的任务 = 时间归属阶段∈[a,b]的全部任务列（不要求索引连续）
特征计算（与旧管线 Calculate_method.py 逐行一致，已验证 r=1.0000）：
  LE/LAсc/RPI/LS/完成率 × (video/chapter/homework/all)
与旧结果的关系：
  任务分组从「章节索引人工划分」改为「最早完成时间归属」，预期特征值不同
  （一致率38-50%的任务重新归属），这正是新划分的研究价值，不做旧值对照。
完整性自检（代替旧值对照）：
  A. 每K全前缀窗口任务并集 = 全部73列（无遗漏）
  B. 每年每K行数 = master行数（无学生丢失）
  C. 特征值域: LE/LS/完成率∈[0,1]
"""
import os
import sys
import io
import pandas as pd
import numpy as np
from tqdm import tqdm

# stdout重包装（GBK控制台防中文乱码）。2026-09-02修复：已utf-8时跳过——
# 若上游（如oulad_v7_pipeline）已包装过，对同一buffer二次包装会产生孤儿
# wrapper（失去引用后被GC时close()关闭共享buffer→下游"I/O operation on
# closed file"，GC时序相关、难复现）。确需包装时保留旧对象引用防GC关闭。
try:
    _enc = (getattr(sys.stdout, 'encoding', '') or '').lower().replace('-', '')
    if _enc != 'utf8':
        _OLD_STDOUT = sys.stdout          # 保引用：防旧wrapper被GC关闭共享buffer
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
except Exception:
    pass
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config_rebuild as C

# ==================== 路径 ====================
REBUILD_DIR = os.path.dirname(os.path.abspath(__file__))
MAP_DIR = os.path.join(REBUILD_DIR, 'stage_mapping_timebased')
OUT_ROOT = os.path.join(REBUILD_DIR, 'rebuilt_data_v2', 'stages')
REPORT_DIR = os.path.join(REBUILD_DIR, 'reports')


# ==================== 特征计算（精确移植，与pipeline_stages.py一致） ====================

def calc_le_range(values, index):
    """LE: (max-x)/(max-min)，x<=0记0，按列计算后行均值，再除以最大值"""
    if values is None or values.shape[1] == 0:
        return pd.Series(0.0, index=index)
    max_values = values.max(axis=0)
    min_values = values[values > 0].min(axis=0).fillna(0)
    diff = max_values - min_values
    normalized = pd.DataFrame(0.0, index=values.index, columns=values.columns)
    for col in values.columns:
        if diff[col] > 0:
            normalized[col] = np.where(values[col] > 0,
                                       (max_values[col] - values[col]) / diff[col], 0)
    le = normalized.mean(axis=1)
    max_le = le.max()
    return le / max_le if max_le > 0 else le


def calc_ls_range(values, index):
    """LS: 行级时间间隔熵，除以该范围内的最大熵值"""
    if values is None or values.shape[1] < 2:
        return pd.Series(0.0, index=index)
    result = []
    for idx in values.index:
        row = values.loc[idx].values.astype(float)
        positive = np.sort(row[row > 0])
        if len(positive) < 2:
            result.append(0.0)
            continue
        diffs = np.diff(positive)
        diffs = diffs[diffs > 0]
        if len(diffs) == 0 or diffs.sum() == 0:
            result.append(0.0)
            continue
        probs = diffs / diffs.sum()
        entropy = -np.sum(probs * np.log(probs + 1e-10))
        result.append(entropy)
    series = pd.Series(result, index=values.index)
    max_val = series.max()
    return series / max_val if max_val > 0 else series


def calc_lacc_rpi_range(values, index):
    """LAcc: 0→列max*1.1替换后，与列min的差距的二阶差分均值（min-max归一化）
       RPI: 与列中位数偏差的行和（max-abs归一化）"""
    lacc = pd.Series(0.0, index=index)
    rpi = pd.Series(0.0, index=index)
    if values is None or values.shape[1] == 0:
        return lacc, rpi
    sub_df = values.copy()
    for col in sub_df.columns:
        max_val = sub_df[col].max()
        if max_val > 0:
            sub_df.loc[sub_df[col] == 0, col] = max_val * 1.1
    if sub_df.shape[1] >= 3:
        min_vals = sub_df.min(axis=0)
        gap = sub_df.subtract(min_vals, axis=1)
        velocity = gap.diff(axis=1).fillna(0)
        acceleration = velocity.diff(axis=1).fillna(0)
        raw_lacc = acceleration.mean(axis=1)
        mn, mx = raw_lacc.min(), raw_lacc.max()
        if mx != mn:
            lacc = (raw_lacc - mn) / (mx - mn)
    medians = sub_df.median(axis=0)
    deviations = sub_df.subtract(medians, axis=1)
    raw_rpi = deviations.sum(axis=1)
    max_abs = abs(raw_rpi).max()
    if max_abs > 0:
        rpi = raw_rpi / max_abs
    return lacc, rpi


def calc_completion(data, index):
    """完成率: (x < 全局max*0.99) 的列占比"""
    if data is None or data.shape[1] == 0:
        return pd.Series(0.0, index=index)
    max_val = data.max().max()
    if max_val > 0:
        return (data < max_val * 0.99).mean(axis=1)
    return pd.Series(0.0, index=data.index)


# ==================== 时间映射驱动的任务选择 ====================

def _idx(col):
    """'任务点完成时间.5' → 5"""
    return int(col.split('.')[-1])


def window_task_cols(tmap, K, a, b):
    """【关键点】窗口[a,b]的任务 = 时间归属阶段∈[a,b]的全部任务列。
    与旧管线不同：列索引不要求连续（时间归属可能交错），
    但输出时按列索引排序，保持文件列序稳定。"""
    col = f'stage_K{K}'
    sub = tmap[(tmap[col] >= a) & (tmap[col] <= b)]
    v = sorted([c for c in sub['task_col'] if c.startswith('任务点完成时间.')], key=_idx)
    t = sorted([c for c in sub['task_col'] if c.startswith('章节测验完成时间.')], key=_idx)
    h = sorted([c for c in sub['task_col'] if c.startswith('作业完成时间.')], key=_idx)
    return v, t, h


def build_stage_file(master, sel_v, sel_t, sel_h):
    """构建窗口特征文件：基础信息 + 窗口内原始列 + 五组动态因子"""
    # 原始列：成绩/反刍比/观看时长按窗口内任务索引展开
    tg = [f'章节测验成绩.{_idx(c)}' for c in sel_t if f'章节测验成绩.{_idx(c)}' in master.columns]
    hg = [f'作业成绩.{_idx(c)}' for c in sel_h if f'作业成绩.{_idx(c)}' in master.columns]
    sel_r = [f'反刍比.{_idx(c)}' for c in sel_v if f'反刍比.{_idx(c)}' in master.columns]
    sel_w = [f'观看时长.{_idx(c)}' for c in sel_v if f'观看时长.{_idx(c)}' in master.columns]

    idx = master.index
    base_cols = ['SID', 'grade', 'grade_label', 'MOOCgrade', '作业总成绩',
                 '总讨论数', '发表讨论', '回复讨论', '获赞数']
    out = master[[c for c in base_cols if c in master.columns]].copy()

    calc_df = master[['SID'] + sel_v + sel_t + sel_h].copy()
    size1 = 1 + len(sel_v)
    size2 = size1 + len(sel_t)
    size3 = size2 + len(sel_h)
    v1 = calc_df.iloc[:, 1:size1] if size1 > 1 else None
    v2 = calc_df.iloc[:, size1:size2] if size2 > size1 else None
    v3 = calc_df.iloc[:, size2:size3] if size3 > size2 else None

    feats = pd.DataFrame(index=idx)
    le_v, le_c, le_h = (calc_le_range(v, idx) for v in (v1, v2, v3))
    feats['LE_video'] = le_v
    feats['LE_chapter'] = le_c
    feats['LE_homework'] = le_h
    n_active_le = sum(1 for v in (v1, v2, v3) if v is not None and v.shape[1] > 0)
    feats['LE_all'] = (le_v + le_c + le_h) / n_active_le if n_active_le else 0.0

    ls_v, ls_c, ls_h = (calc_ls_range(v, idx) for v in (v1, v2, v3))
    feats['LS_video'] = ls_v
    feats['LS_chapter'] = ls_c
    feats['LS_homework'] = ls_h
    n_active_ls = sum(1 for v in (v1, v2, v3) if v is not None and v.shape[1] >= 2)
    feats['LS_all'] = (ls_v + ls_c + ls_h) / n_active_ls if n_active_ls else 0.0

    lacc_v, rpi_v = calc_lacc_rpi_range(v1, idx)
    lacc_c, rpi_c = calc_lacc_rpi_range(v2, idx)
    lacc_h, rpi_h = calc_lacc_rpi_range(v3, idx)
    feats['LAcc_video'] = lacc_v
    feats['LAcc_chapter'] = lacc_c
    feats['LAcc_homework'] = lacc_h
    feats['RPI_video'] = rpi_v
    feats['RPI_chapter'] = rpi_c
    feats['RPI_homework'] = rpi_h
    n_active_lr = sum(1 for v in (v1, v2, v3) if v is not None and v.shape[1] >= 1)
    feats['LAcc_all'] = (lacc_v + lacc_c + lacc_h) / n_active_lr if n_active_lr else 0.0
    feats['RPI_all'] = (rpi_v + rpi_c + rpi_h) / n_active_lr if n_active_lr else 0.0

    cp_v = calc_completion(v1, idx)
    cp_c = calc_completion(v2, idx)
    cp_h = calc_completion(v3, idx)
    feats['完成率_video'] = cp_v
    feats['完成率_chapter'] = cp_c
    feats['完成率_homework'] = cp_h
    total = len(sel_v) + len(sel_t) + len(sel_h)
    if total > 0:
        feats['完成率_all'] = (cp_v * len(sel_v) + cp_c * len(sel_t) + cp_h * len(sel_h)) / total
    else:
        feats['完成率_all'] = 0.0

    feats = feats.replace([np.inf, -np.inf], 0).fillna(0)

    for c in sel_v + sel_t + sel_h + tg + hg + sel_r + sel_w:
        out[c] = master[c].values
    for c in feats.columns:
        out[c] = feats[c].values
    return out


# ==================== 主流程 ====================

def main():
    os.makedirs(OUT_ROOT, exist_ok=True)
    os.makedirs(REPORT_DIR, exist_ok=True)
    lines = []

    def log(s=''):
        print(s)
        lines.append(str(s))

    log('=' * 70)
    log('Step 2: 时间驱动阶段特征构建（rebuilt_data_v2）')
    log(f'时间: {pd.Timestamp.now()}')
    log('任务分组 = Step1时间归属映射；特征计算与旧管线逐行一致')
    log('=' * 70)

    n_files = 0
    for year in C.YEARS:
        master = pd.read_csv(os.path.join(C.MASTER_DIR, f'master_{year}.csv'))
        tmap = pd.read_csv(os.path.join(MAP_DIR, f'task_stage_map_allK_{year}.csv'))
        all_tasks = set(tmap['task_col'])
        log(f'\n===== {year}: {master.shape[0]}学生, {len(all_tasks)}任务列 =====')

        for K in C.STAGE_KS:
            outdir = os.path.join(OUT_ROOT, f'K{K}', f'data{year}')
            os.makedirs(outdir, exist_ok=True)
            # 自检A：全前缀任务并集=全部任务
            v_all, t_all, h_all = window_task_cols(tmap, K, 1, K)
            union = set(v_all + t_all + h_all)
            assert union == all_tasks, f'{year} K={K} 任务覆盖不全: {len(union)}/{len(all_tasks)}'
            n_win = 0
            for a in range(1, K + 1):
                for b in range(a, K + 1):
                    win = ''.join(str(x) for x in range(a, b + 1))
                    sel_v, sel_t, sel_h = window_task_cols(tmap, K, a, b)
                    df = build_stage_file(master, sel_v, sel_t, sel_h)
                    # 自检B：行数一致
                    assert df.shape[0] == master.shape[0], f'{year} K={K} win={win} 行数异常'
                    df.to_csv(os.path.join(outdir, f'Jieduan{win}.csv'),
                              index=False, encoding='utf-8-sig')
                    n_win += 1
                    n_files += 1
            # 自检C：K=5全前缀值域
            if K == 5:
                full = pd.read_csv(os.path.join(outdir, f'Jieduan{"12345"[:5]}.csv'))
                for c in ['LE_all', 'LS_all', '完成率_all']:
                    ok = full[c].between(0, 1).all()
                    if not ok:
                        log(f'  [WARN] {year} {c} 值域越界: [{full[c].min():.3f}, {full[c].max():.3f}]')
            log(f'  K={K}: {n_win}窗口 | 全前缀任务: v{len(v_all)}+t{len(t_all)}+h{len(h_all)}={len(union)}')

    log('')
    log(f'共生成 {n_files} 个窗口文件')
    log('[Step 2 DONE]')
    with open(os.path.join(REPORT_DIR, 'step2_timebased_stages_log.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))


if __name__ == '__main__':
    main()
