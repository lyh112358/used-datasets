# -*- coding: utf-8 -*-
"""
Phase 1.3 + 1.6: BCS行为变化斜率 + 私有数据统一特征表
================================================================
对每个 (K, 截断点j, year) 构建统一特征表 features/unified/K{K}_T{j}_{year}.csv：

特征组成（全部仅用截断时点前可得数据）：
1. 窗口因子特征：所有连续子窗口(a,b), b<=j 的
   LE/LS/LAcc/RPI × {video,chapter,homework,all} + 完成率 × {video,chapter,homework,all}
   列名后缀 __w{a}{b}（如 LE_all__w12）
2. BCS斜率：相邻单阶段窗口因子差值
   BCS_{因子}_{通道}__s{i}{i+1} = factor(stage i+1) - factor(stage i)，i<j
3. 原始行为列（截断内）：讨论4项 + 反刍比/观看时长聚合（sum/mean/max）
   + 章节测验/作业成绩原始列（学期内可得，暂保留，后续筛选）
4. KT知识状态特征（若存在 kt/ks_features/K{K}_T{j}_{year}.csv）

防泄漏：grade/grade_label/MOOCgrade/作业总成绩/offlinegrade/期末排名/
        考试排名类/*_fg 全部不进入特征表（grade_label单独存为标签列）
标签：grade_label（方案B）
"""
import os
import sys
import io
import json
import numpy as np
import pandas as pd

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config_rebuild as C

FEAT_DIR = os.path.join(C.REBUILD_DIR, 'features', 'unified')
KS_DIR = os.path.join(C.REBUILD_DIR, 'kt', 'ks_features')

FACTOR_COLS = [f'{f}_{ch}' for f in ['LE', 'LS', 'LAcc', 'RPI', '完成率']
               for ch in ['video', 'chapter', 'homework', 'all']]
DISCUSS_COLS = ['总讨论数', '发表讨论', '回复讨论', '获赞数']
LEAKAGE_COLS = {'grade', 'grade_label', 'MOOCgrade', '作业总成绩', 'offlinegrade',
                '期末排名', 'grade_source', 'year'}


def load_window(K, year, win):
    p = os.path.join(C.STAGES_ROOT, f'K{K}', f'data{year}', f'Jieduan{win}.csv')
    return pd.read_csv(p)


def windows_upto(K, j):
    """截断于阶段j时的全部连续子窗口（按你的实验协议）"""
    return [''.join(str(x) for x in range(a, b + 1))
            for a in range(1, j + 1) for b in range(a, j + 1)]


def build_unified(K, j, year, log):
    wins = windows_upto(K, j)
    base = load_window(K, year, wins[0]) if wins else None
    if base is None:
        return None
    sid_col = base['SID']

    parts = []
    # ---- 1. 窗口因子特征 ----
    for w in wins:
        df = base if w == wins[0] else load_window(K, year, w)
        sub = df[['SID'] + [c for c in FACTOR_COLS if c in df.columns]].copy()
        sub.columns = ['SID'] + [f'{c}__w{w}' for c in sub.columns[1:]]
        parts.append(sub.set_index('SID'))
    feat = parts[0].join(parts[1:], how='outer')

    # ---- 2. BCS斜率（相邻单阶段窗口因子差）----
    single = {}
    for i in range(1, j + 1):
        w = str(i)
        df = base if w == wins[0] else load_window(K, year, w)
        single[i] = df.set_index('SID')[[c for c in FACTOR_COLS if c in df.columns]]
    bcs = {}
    for i in range(1, j):
        f_next, f_prev = single[i + 1], single[i]
        for c in FACTOR_COLS:
            if c in f_next.columns and c in f_prev.columns:
                bcs[f'BCS_{c}__s{i}{i+1}'] = f_next[c] - f_prev[c]
    if bcs:
        feat = feat.join(pd.DataFrame(bcs, index=single[1].index), how='left')

    # ---- 3. 原始行为列（截断内）----
    full = load_window(K, year, ''.join(str(x) for x in range(1, j + 1)))
    raw = full.set_index('SID')
    for c in DISCUSS_COLS:
        if c in raw.columns:
            feat[c] = raw[c]
    # 反刍比/观看时长聚合（截断内已有列）
    for prefix in ['反刍比', '观看时长']:
        cols = [c for c in raw.columns if c.startswith(prefix + '.')]
        if cols:
            feat[f'{prefix}_sum'] = raw[cols].sum(axis=1)
            feat[f'{prefix}_mean'] = raw[cols].mean(axis=1)
            feat[f'{prefix}_max'] = raw[cols].max(axis=1)
    # 章节测验/作业成绩原始列（学期内可得，暂保留待后续筛选）
    for prefix in ['章节测验成绩', '作业成绩']:
        cols = [c for c in raw.columns if c.startswith(prefix + '.')]
        for c in cols:
            feat[f'{c}__raw'] = raw[c]

    # ---- 4. KT知识状态特征 ----
    ks_path = os.path.join(KS_DIR, f'K{K}_T{j}_{year}.csv')
    if os.path.exists(ks_path):
        ks = pd.read_csv(ks_path).set_index('SID')
        feat = feat.join(ks, how='left')

    # ---- 标签 ----
    feat['grade_label'] = raw['grade_label']
    feat['year'] = year
    feat = feat.replace([np.inf, -np.inf], np.nan)
    return feat.reset_index()


def main():
    os.makedirs(FEAT_DIR, exist_ok=True)
    log_lines = []

    def log(s=''):
        print(s)
        log_lines.append(str(s))

    log("=" * 60)
    log("Phase 1.3+1.6: BCS + 私有统一特征表")
    log(f"时间: {pd.Timestamp.now()}")
    log("=" * 60)

    for year in C.YEARS:
        for K in C.STAGE_KS:
            for j in range(1, K + 1):
                feat = build_unified(K, j, year, log)
                out = os.path.join(FEAT_DIR, f'K{K}_T{j}_{year}.csv')
                feat.to_csv(out, index=False, encoding='utf-8-sig')
        f_full = pd.read_csv(os.path.join(FEAT_DIR, f'K{K}_T{K}_{year}.csv'))
        log(f"  {year}: K全档完成，最终截断特征表 {f_full.shape[0]}行×{f_full.shape[1]}列")

    # 汇总
    rows = []
    for K in C.STAGE_KS:
        f = pd.read_csv(os.path.join(FEAT_DIR, f'K{K}_T{K}_2025.csv'))
        rows.append({'K': K, 'cols_final': f.shape[1],
                     'n_windows': K * (K + 1) // 2,
                     'has_KT': any(c.startswith('KS_') for c in f.columns)})
    log("\n" + pd.DataFrame(rows).to_string(index=False))

    with open(os.path.join(C.REPORT_DIR, 'phase1_3_features_log.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(log_lines))
    print("\n[Phase 1.3+1.6 DONE]")


if __name__ == '__main__':
    main()
