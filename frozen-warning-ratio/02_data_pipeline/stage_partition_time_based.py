# -*- coding: utf-8 -*-
"""
Step 1: 时间驱动阶段划分器（最终版）
=========================================
规则（用户定义并确认，2026-08-26）：
  1. T_start = 全体真实行为事件的最早时间（任务完成 / 考试日期）
  2. T_end   = 期末考试日期（考试名称含"期末"；缺失则取全部考试最大日期）
  3. K∈{2..8}：[T_start, 划分轴终点] 按日历时间均匀划分 K 段
  4. 任务归属：任务列「最早真实完成时间」落入的阶段
     —— 任务是原子整体，全体学生的行为（无论完成多晚）都归属该阶段
  5. 截断语义：截断于阶段j = 使用归属阶段≤j 的全部任务
  6. 【延期学期规则】若「期末考试日期 − 学生全部真实完成时间max」> 60天：
     划分轴终点 = 学生活动终止日（教学期结束），延期期末考试 clamp 到最后阶段K
     （实证：2022年疫情提前离校，行为2022-12-06终止，期末延期至2023-03-05，gap=89天；
      正常年份 gap 仅16-32天。即"前几个阶段正常划分，最后阶段延长到期末考试结束"）
  7. 任务列覆盖：全部73列（视频50+章节测验13+作业10）——用户确认覆盖全部视频
     （注意：旧人工划分只覆盖37个视频列，这是对旧管线的实质修正）

【关键点】惩罚值识别：
  master时间列为Unix秒级时间戳；旧管线惩罚值 = 该列max×1.3。
  以2020年为例 1.60e9×1.3≈2.08e9 → 2036年，远超学期窗口。
  因此真实值窗口 [1.55e9(2019-08), 1.80e9(2027-01)]，窗口外=惩罚值。
  （注：各班惩罚值基于各自班级文件max，数值不唯一，无法用"恒等值"法，
    时间窗口法对全班各自惩罚均稳健。）

【关键点】防泄漏：
  任务归属仅依赖"最早完成时间"（任务开放信号），不依赖个体未来行为；
  截断按阶段进度（归属≤j），学生跨阶段完成的晚行为完整计入——与旧
  Jieduan文件的语义一致（"教学进度视角"）。

输出：
  stage_mapping_timebased/exam_dates_{year}.csv        各年考试日期清单
  stage_mapping_timebased/task_stage_map_K{K}_{year}.csv  任务→阶段映射
  stage_mapping_timebased/partition_bounds_{year}.csv  各K的时间边界
  reports/step1_time_partition_report.txt              总报告（含K=5新旧对照）
"""
import os
import re
import glob
import json
import pandas as pd
import numpy as np
from tqdm import tqdm

# ==================== 路径 ====================
EDM_ROOT = r"D:\Develop\Workshop"
REBUILD_DIR = os.path.join(EDM_ROOT, "10_datasets", "20_pipelines", "private_rebuild")
MASTER_DIR = os.path.join(REBUILD_DIR, "rebuilt_data", "master")
OUT_DIR = os.path.join(REBUILD_DIR, "stage_mapping_timebased")
REPORT_DIR = os.path.join(REBUILD_DIR, "reports")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(REPORT_DIR, exist_ok=True)

YEARS = [2020, 2021, 2022, 2023, 2024, 2025]
STAGE_KS = [2, 3, 4, 5, 6, 7, 8]

# 真实时间戳窗口（惩罚值≈年份×1.3 → 2036年后，被窗口排除）
W_LO, W_HI = 1.55e9, 1.80e9

# 2024/2025 各学院考试记录解压目录（考试名称在 xls 内 row1）
EXAM_ZIP_DIRS = {
    2024: [
        os.path.join(EDM_ROOT, "10_datasets", "00_raw", "private_course", "完成-2024级-计算机-理论-课设（本级开始改课设评价方式，课设有OJ考试）",
                     "完成-2024级-计算机-理论-课设（本级开始改课设评价方式，课设有OJ考试）", "考试记录_解压"),
        os.path.join(EDM_ROOT, "10_datasets", "00_raw", "private_course", "完成-2024级-软件-理论-课设（本级开始改课设评价方式，课设有OJ考试）",
                     "完成-2024级-软件-理论-课设（本级开始改课设评价方式，课设有OJ考试）", "考试记录_解压"),
    ],
    2025: [
        os.path.join(EDM_ROOT, "10_datasets", "00_raw", "private_course", "完成-2025级-计算机-理论", "完成-2025级-计算机-理论", "考试记录_解压"),
        os.path.join(EDM_ROOT, "10_datasets", "00_raw", "private_course", "完成-2025级-软件-理论", "完成-2025级-软件-理论", "考试记录_解压"),
        os.path.join(EDM_ROOT, "10_datasets", "00_raw", "private_course", "完成-2025级-商管物流-理论", "完成-2025级-商管物流-理论", "考试记录_解压"),
    ],
}
OFFLINE_DIRS = {
    2020: os.path.join(EDM_ROOT, "10_datasets", "00_raw", "private_course", "data2020", "offline"),   # Class*.xlsx 多sheet周考+期末
    2021: os.path.join(EDM_ROOT, "10_datasets", "00_raw", "private_course", "data2021", "offline"),   # 212101.xlsx等 4sheet
    2022: os.path.join(EDM_ROOT, "10_datasets", "00_raw", "private_course", "data2022", "offline"),   # 3学院融合xlsx
    2023: os.path.join(EDM_ROOT, "10_datasets", "00_raw", "private_course", "data2023", "offline"),   # 3学院融合xlsx
}


# ==================== 考试名称→日期 ====================
def parse_date_from_name(name):
    """从考试名称提取日期，兼容 '2022-11-7' 与 '20241105' 两种格式。
    【关键点】只匹配20开头的年份，避免误匹配学号(2125xxxx)。"""
    s = str(name)
    m = re.search(r'(20\d{2})-(\d{1,2})-(\d{1,2})', s)
    if m:
        return pd.Timestamp(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.search(r'(20\d{2})(\d{2})(\d{2})', s)
    if m:
        return pd.Timestamp(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None


# 【关键点】2022级考试名称年份笔误修正（exam_name保留原名，仅修正日期）
# 实证①: 两场考试学生SID 158/165、166/167 匹配master_2022（匹配master_2021=0）→ 属2022级非2021级
# 实证②: 同sheet相邻场次日期为2022-11-17/2023-02-28（第2次周考/期末考试sheet）
# 实证③: "实验1-王"在2022-11-11(第1次周考)→"实验2-王"应为2022-11-18（当日确为周五，与名称一致）
# 实证④: "20220302期末考试题"落在2022级延期期末簇2023-02-20~2023-03-05内→应为2023-03-02
EXAM_NAME_DATE_FIX = {
    '20211118周五上午实验2-王': pd.Timestamp(2022, 11, 18),
    '20220302期末考试题': pd.Timestamp(2023, 3, 2),
}


def collect_exam_dates(year):
    """收集某年全部考试日期 → DataFrame(exam_name, exam_date, is_final)"""
    rows = []
    if year in (2020, 2021):
        for f in tqdm(sorted(glob.glob(os.path.join(OFFLINE_DIRS[year], '*.xlsx'))),
                      desc=f'考试日期{year}', leave=False):
            try:
                xl = pd.ExcelFile(f)
                for s in xl.sheet_names:
                    df = xl.parse(s, nrows=1)
                    if '考试开始时间' in df.columns:
                        t = pd.to_datetime(df['考试开始时间'].dropna(), errors='coerce')
                        t = t.dropna()
                        if len(t):
                            rows.append({'exam_name': s, 'exam_date': t.iloc[0].normalize(),
                                         'is_final': '期末' in s})
            except Exception as e:
                print(f'  [warn] {os.path.basename(f)}: {e}')
    elif year in (2022, 2023):
        for f in tqdm(sorted(glob.glob(os.path.join(OFFLINE_DIRS[year], '*.xlsx'))),
                      desc=f'考试日期{year}', leave=False):
            try:
                xl = pd.ExcelFile(f)
                for s in xl.sheet_names:
                    df = xl.parse(s)
                    if '考试名称' in df.columns:
                        for name in df['考试名称'].dropna().unique():
                            # 【关键点】优先查年份笔误修正表（见EXAM_NAME_DATE_FIX注释）
                            d = EXAM_NAME_DATE_FIX.get(str(name)) or parse_date_from_name(name)
                            if d is not None:
                                rows.append({'exam_name': str(name), 'exam_date': d,
                                             'is_final': '期末' in str(name)})
            except Exception as e:
                print(f'  [warn] {os.path.basename(f)}: {e}')
    elif year in EXAM_ZIP_DIRS:
        # 2024/2025：每个解压目录读1个样例文件（header=0按列名取'考试名称'，两类文件格式通用：
        # 考评记录=[登录名,姓名,考试名称,...]；单人明细=[考试名称,考试时间,试题题目,...]）
        for base in EXAM_ZIP_DIRS[year]:
            for d in tqdm(sorted(glob.glob(os.path.join(base, '*'))), desc=f'考试日期{year}', leave=False):
                if not os.path.isdir(d):
                    continue
                fs = glob.glob(os.path.join(d, '*.xls')) + glob.glob(os.path.join(d, '*.xlsx'))
                if not fs:
                    continue
                try:
                    df = pd.read_excel(fs[0], header=0, nrows=2)
                    if '考试名称' in df.columns and len(df):
                        name = str(df['考试名称'].iloc[0])
                        dt = None
                        # 【关键点】2025"考试时间"为范围格式"2025-12-15 08:20:00-10:50:00"，
                        # 用正则提取日期部分；2024考评记录无考试时间列→从名称提取
                        if '考试时间' in df.columns:
                            m = re.search(r'(\d{4})-(\d{1,2})-(\d{1,2})', str(df['考试时间'].iloc[0]))
                            if m:
                                dt = pd.Timestamp(int(m.group(1)), int(m.group(2)), int(m.group(3)))
                        if dt is None:
                            dt = parse_date_from_name(name)
                        if dt is not None:
                            rows.append({'exam_name': name, 'exam_date': dt,
                                         'is_final': '期末' in name})
                except Exception as e:
                    print(f'  [warn] {os.path.basename(d)}: {e}')
    df = pd.DataFrame(rows).drop_duplicates(subset=['exam_name', 'exam_date'])
    # 【关键点】学年窗口过滤：安全网，剔除跨学年异常记录
    # （2022级文件中两场年份笔误考试已由EXAM_NAME_DATE_FIX修正日期，不再触发过滤）
    # 窗口取宽松 [year-08-01, (year+1)-07-31]：下学期初的课设/补考仍保留（如2024课设2025-03-28）
    lo = pd.Timestamp(year, 8, 1)
    hi = pd.Timestamp(year + 1, 7, 31)
    n0 = len(df)
    df = df[(df['exam_date'] >= lo) & (df['exam_date'] <= hi)]
    if n0 > len(df):
        dropped = n0 - len(df)
        print(f'  [学年窗口过滤] {year}: 剔除{dropped}场窗口外异常考试记录')
    return df.sort_values('exam_date').reset_index(drop=True)


# ==================== 任务列真实时间 ====================
def real_times(col):
    """窗口过滤：剔除惩罚值（×1.3后落在2036年，远超窗口）"""
    v = pd.to_numeric(col, errors='coerce').dropna()
    return v[(v > W_LO) & (v < W_HI)]


def task_columns(master):
    video = sorted([c for c in master.columns if c.startswith('任务点完成时间.')],
                   key=lambda c: int(c.split('.')[-1]))
    chapter = sorted([c for c in master.columns if c.startswith('章节测验完成时间.')],
                     key=lambda c: int(c.split('.')[-1]))
    homework = sorted([c for c in master.columns if c.startswith('作业完成时间.')],
                      key=lambda c: int(c.split('.')[-1]))
    return video, chapter, homework


def assign_stage(t, bounds):
    """时间戳t → 阶段号(1-based)；越界clamp（课设测试晚于期末→最后阶段）"""
    for i in range(len(bounds) - 1):
        if bounds[i] <= t < bounds[i + 1]:
            return i + 1
    return len(bounds) - 1 if t >= bounds[-1] else 1


# ==================== 旧人工划分（用于对照） ====================
BASE_STAGES = [
    (0, 11, 0, 4, 0, 3),    # 阶段1: 视频[0,11) 测验[0,4) 作业[0,3)
    (11, 22, 4, 7, 3, 6),   # 阶段2: 视频[11,22) 测验[4,7) 作业[3,6)
    (22, 24, 7, 8, 6, 6),   # 阶段3: 视频[22,24) 测验[7,8) 作业空
    (24, 28, 8, 11, 6, 8),  # 阶段4: 视频[24,28) 测验[8,11) 作业[6,8)
    (28, 37, 11, 13, 8, 10) # 阶段5: 视频[28,37) 测验[11,13) 作业[8,10)
]

def old_stage_map():
    """旧人工划分：任务列→阶段（K=5基线）"""
    m = {}
    for si, (v0, v1, t0, t1, h0, h1) in enumerate(BASE_STAGES, 1):
        for i in range(v0, v1):
            m[f'任务点完成时间.{i}'] = si
        for i in range(t0, t1):
            m[f'章节测验完成时间.{i}'] = si
        for i in range(h0, h1):
            m[f'作业完成时间.{i}'] = si
    return m


# ==================== 主流程 ====================
def main():
    lines = []
    def log(s=''):
        print(s)
        lines.append(str(s))

    log('=' * 70)
    log('Step 1: 时间驱动阶段划分器')
    log('规则: T_start=最早真实事件, T_end=期末考试, K均匀划分,')
    log('      任务按「最早完成时间」归属（原子整体），跨阶段划入较早阶段')
    log('=' * 70)

    all_task_maps = {}   # {(K, year): DataFrame}
    bounds_store = {}    # {year: {K: bounds}}

    for year in YEARS:
        log('')
        log(f'===== {year} =====')
        # ---- 考试日期 ----
        exams = collect_exam_dates(year)
        exams.to_csv(os.path.join(OUT_DIR, f'exam_dates_{year}.csv'),
                     index=False, encoding='utf-8-sig')
        final_exams = exams[exams['is_final']]
        if len(final_exams):
            t_end = final_exams['exam_date'].max()
            log(f'考试数={len(exams)}（期末标记={len(final_exams)}场）')
            log(f'T_end(期末)={t_end.date()}  考试范围: {exams["exam_date"].min().date()} ~ {exams["exam_date"].max().date()}')
        else:
            t_end = exams['exam_date'].max()
            log(f'考试数={len(exams)}（无"期末"标记，取最大考试日期）')
            log(f'T_end={t_end.date()}  考试范围: {exams["exam_date"].min().date()} ~ {exams["exam_date"].max().date()}')

        # ---- master任务最早时间 ----
        master = pd.read_csv(os.path.join(MASTER_DIR, f'master_{year}.csv'))
        video, chapter, homework = task_columns(master)
        log(f'任务列: 视频={len(video)} 章节测验={len(chapter)} 作业={len(homework)}')

        task_info = []
        for col in tqdm(video + chapter + homework, desc=f'任务归属{year}', leave=False):
            v = real_times(master[col])
            n_pen = int((~master[col].dropna().between(W_LO, W_HI)).sum())
            if len(v):
                task_info.append({'task_col': col, 'earliest': v.min(), 'n_real': len(v), 'n_penalty': n_pen})
            else:
                # 【关键点】无人真实完成 → 归属最后阶段（保守+防泄漏：截断前不可见）
                task_info.append({'task_col': col, 'earliest': np.nan, 'n_real': 0, 'n_penalty': n_pen})
        tdf = pd.DataFrame(task_info)

        # 【关键点】延期学期判定与处理（用户确认规则，2026-08-26）：
        #   若「期末考试日期 − 学生全部真实完成时间的max」> 60天，判定为延期学期
        #   （实证：2022年疫情提前离校，学生行为2022-12-06彻底终止，期末延期至2023-03-05，gap=89天；
        #    正常年份gap仅16-32天）。
        #   处理（用户示例方案）：前几个阶段在教学期内正常均匀划分，
        #   最后一个阶段延长到期末考试结束（期末日期 > 划分终点时 clamp 到阶段K）。
        all_real = pd.concat([real_times(master[c]) for c in video + chapter + homework])
        student_max = pd.to_datetime(all_real.max(), unit='s')
        gap_days = (t_end - student_max).days
        if gap_days > 60:
            t_partition_end = student_max
            log(f'[延期学期] {year}: 学生行为终止={student_max.date()}, 期末={t_end.date()}, gap={gap_days}天')
            log(f'  → 划分轴终点改为教学期结束 {t_partition_end.date()}，期末考试clamp到最后阶段')
        else:
            t_partition_end = t_end

        # ---- T_start ----
        earliest_task = tdf['earliest'].min()
        earliest_exam = exams['exam_date'].min()
        t_start = min(pd.Timestamp(earliest_task, unit='s'), earliest_exam)
        log(f'T_start={t_start.date()}（最早任务完成={pd.Timestamp(earliest_task, unit="s").date()}, 最早考试={earliest_exam.date()}）')
        span_s = (t_partition_end - t_start).total_seconds()
        log(f'划分轴: [{t_start.date()} → {t_partition_end.date()}] 跨度={span_s/86400:.1f}天（期末考试={t_end.date()}）')

        # ---- 各K划分+归属 ----
        bounds_store[year] = {}
        for K in STAGE_KS:
            bounds = [t_start.timestamp() + i * span_s / K for i in range(K + 1)]
            bounds_store[year][K] = bounds
            tdf[f'stage_K{K}'] = tdf['earliest'].apply(
                lambda t: assign_stage(t, bounds) if pd.notna(t) else K)
            # 考试归属（同一时间轴；晚于划分终点的考试——延期期末——clamp到最后阶段）
            exams[f'stage_K{K}'] = exams['exam_date'].apply(lambda d: assign_stage(d.timestamp(), bounds))
            all_task_maps[(K, year)] = tdf[['task_col', 'earliest', 'n_real', 'n_penalty', f'stage_K{K}']].copy()

        # 分布摘要
        for K in STAGE_KS:
            dist = tdf[f'stage_K{K}'].value_counts().sort_index()
            log(f'K={K} 各阶段任务数: {dict(dist)}')

        # ---- K=5 新旧对照 ----
        oldm = old_stage_map()
        tdf['old_stage'] = tdf['task_col'].map(oldm)
        both = tdf.dropna(subset=['old_stage'])
        agree = (both['stage_K5'] == both['old_stage']).sum()
        log(f'[K=5对照] 新时间划分 vs 旧人工划分: 一致 {agree}/{len(both)} ({agree/len(both):.1%})')
        diff = both[both['stage_K5'] != both['old_stage']]
        if len(diff):
            log(f'  差异明细（前15）:')
            for _, r in diff.head(15).iterrows():
                log(f'    {r["task_col"]}: 旧={int(r["old_stage"])} 新={int(r["stage_K5"])} '
                    f'最早={pd.Timestamp(r["earliest"], unit="s").date()}')

        # 保存映射
        tdf.to_csv(os.path.join(OUT_DIR, f'task_stage_map_allK_{year}.csv'),
                   index=False, encoding='utf-8-sig')
        exams.to_csv(os.path.join(OUT_DIR, f'exam_dates_{year}.csv'),
                     index=False, encoding='utf-8-sig')

    # 边界保存
    with open(os.path.join(OUT_DIR, 'partition_bounds.json'), 'w', encoding='utf-8') as f:
        json.dump({str(y): {str(K): [pd.Timestamp(b, unit='s').isoformat() for b in bs]
                            for K, bs in kv.items()} for y, kv in bounds_store.items()},
                  f, ensure_ascii=False, indent=2)

    log('')
    log('=' * 70)
    log('Step 1 DONE')
    log('=' * 70)
    with open(os.path.join(REPORT_DIR, 'step1_time_partition_report.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))


if __name__ == '__main__':
    main()
