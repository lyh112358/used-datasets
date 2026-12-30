# -*- coding: utf-8 -*-
"""
统一数据重建管线 Step1：原始特征全量提取（确定性，无人工干预）
================================================================
处理逻辑（与旧管线一致，已逆向验证）：
1. MOOC行为数据：每年所有班级xlsx →
   任务点完成时间 / 章节测验完成时间+成绩 / 作业完成时间+成绩 /
   反刍比 / 观看时长 / 讨论4项 / MOOCgrade
2. 时间惩罚：完成时间列中0/无效值 → 该列有效最大值×1.3（年级层面）
3. 线下考试（2020-2023）：周考/期末的用时与排名 → offlinegrade（排名折算）
4. 最终成绩：
   2020-2023: grade = MOOCgrade*0.4 + offlinegrade
   2024-2025: grade = 学校最终成绩单"总成绩"（sha256(姓名+学号)=SID）
5. 标签（方案B）：grade<60 → 1（含grade=0）；grade>=60 → 0
输出：rebuilt_data/master/master_{year}.csv（全量特征，不做任何列丢弃）
"""
import os
import sys
import io
import re
import json
import glob
import pandas as pd
import numpy as np
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config_rebuild as C

# 引入旧管线的两个纯函数模块（计算逻辑完全一致）
sys.path.insert(0, C.WN)
from Func_offline_gradeinfo import computegrade
import hash as hashmod


def convert_to_timestamp(val):
    """与旧管线一致的时间解析"""
    if pd.isna(val) or str(val).strip() in ['', 'nan', 'NaT', '-', '0', '0.0']:
        return 0
    val_str = str(val).strip()
    if isinstance(val, (int, float)) and val > 1000000000:
        return float(val)
    for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y/%m/%d %H:%M:%S",
                "%Y/%m/%d %H:%M", "%Y-%m-%d", "%Y/%m/%d"]:
        try:
            return datetime.strptime(val_str, fmt).timestamp()
        except Exception:
            continue
    try:
        ts = pd.to_datetime(val_str)
        if pd.notna(ts):
            return ts.timestamp()
    except Exception:
        pass
    return 0


def apply_penalty(df, time_cols):
    """与旧管线一致：0/无效时间 → 该列有效max×1.3"""
    for col in time_cols:
        if col not in df.columns:
            continue
        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        valid = df[col][df[col] > 1000]
        if len(valid) > 0:
            df.loc[df[col] < 1000, col] = valid.max() * C.PENALTY_COEFFICIENT
    return df


def find_sid_column(df):
    for col in df.columns:
        cs = str(col).strip().lower()
        if cs in ['sid', '学号', '学号/工号'] or 'unnamed' in cs:
            return col
    return None


def standardize_df(df, sid_col):
    if sid_col is None:
        return pd.DataFrame()
    df = df.rename(columns={sid_col: 'SID'})
    df['SID'] = df['SID'].astype(str).str.strip()
    df = df[df['SID'].notna() & (df['SID'] != '') & (df['SID'] != 'nan') & (df['SID'] != 'SID')]
    return df.drop_duplicates(subset=['SID'])


# ============================================================
# MOOC 提取（逻辑与 Normal_data_conducted.cond_jointdata_MOOC_Universal 一致）
# ============================================================

def extract_mooc_year(year, log):
    folder = os.path.join(C.WN, f"data{year}", "MOOC")
    if year in (2020, 2021):
        base_sheets = ["学生综合完成情况", "学生学习进度详情"]
    else:
        base_sheets = ["学生学习进度详情", "学生综合完成情况"]

    files = sorted(f for f in os.listdir(folder)
                   if f.endswith('.xlsx') and not f.startswith('~$'))
    log(f"  MOOC文件数: {len(files)}")

    frames, grades = [], []
    for fn in files:
        fp = os.path.join(folder, fn)
        try:
            xls = pd.read_excel(fp, sheet_name=None)
        except Exception as e:
            log(f"    [ERR] {fn}: {e}")
            continue

        # ---- 1. 基础SID表 ----
        base_df = None
        for sn in base_sheets:
            if sn in xls:
                base_df = xls[sn].copy()
                break
        if base_df is None or base_df.empty:
            continue
        student_df = standardize_df(base_df, find_sid_column(base_df))
        if student_df.empty:
            continue
        student_df = student_df[['SID']].copy()

        # ---- 2. 任务点完成详情（视频完成时间） ----
        if "任务点完成详情" in xls:
            try:
                t = pd.read_excel(fp, sheet_name="任务点完成详情", skiprows=2)
                t.dropna(axis=1, thresh=1, inplace=True)
                t = t.rename(columns={t.columns[0]: 'SID'})
                t['SID'] = t['SID'].astype(str).str.strip()
                tcols = [c for c in t.columns if '完成时间' in str(c) and c != 'SID']
                if tcols:
                    sub = t[['SID'] + tcols].rename(
                        columns={c: f'任务点完成时间.{i}' for i, c in enumerate(tcols)})
                    for c in sub.columns:
                        if c != 'SID':
                            sub[c] = sub[c].apply(convert_to_timestamp)
                    student_df = student_df.merge(sub, on='SID', how='left')
            except Exception as e:
                log(f"    [WARN] {fn} 任务点: {e}")

        # ---- 3. 章节测验统计 ----
        if "章节测验统计" in xls:
            try:
                chap = None
                for skip in [1, 0, 2]:
                    try:
                        chap = pd.read_excel(fp, sheet_name="章节测验统计", skiprows=skip)
                        chap.dropna(axis=1, thresh=1, inplace=True)
                        fc = chap.columns[0]
                        tv = chap[fc].dropna().head(3).astype(str)
                        if any(len(v) > 5 and v[0].isdigit() for v in tv):
                            break
                    except Exception:
                        continue
                if chap is not None:
                    chap = chap.rename(columns={chap.columns[0]: 'SID'})
                    chap['SID'] = chap['SID'].astype(str).str.strip()
                    tcols = [c for c in chap.columns if '提交时间' in str(c) and c != 'SID']
                    gcols = [c for c in chap.columns
                             if '成绩' in str(c) and '排名' not in str(c) and c != 'SID']
                    res = chap[['SID']].copy()
                    for i, c in enumerate(tcols):
                        res[f'章节测验完成时间.{i}'] = chap[c].apply(convert_to_timestamp)
                    for i, c in enumerate(gcols):
                        res[f'章节测验成绩.{i}'] = pd.to_numeric(chap[c], errors='coerce').fillna(0)
                    student_df = student_df.merge(res, on='SID', how='left')
            except Exception as e:
                log(f"    [WARN] {fn} 章节: {e}")

        # ---- 4. 作业统计 ----
        if "作业统计" in xls:
            try:
                hw = None
                for skip in [1, 0, 2]:
                    try:
                        hw = pd.read_excel(fp, sheet_name="作业统计", skiprows=skip)
                        hw.dropna(axis=1, thresh=1, inplace=True)
                        fc = hw.columns[0]
                        tv = hw[fc].dropna().head(3).astype(str)
                        if any(len(v) > 5 and v[0].isdigit() for v in tv):
                            break
                    except Exception:
                        continue
                if hw is not None:
                    hw = hw.rename(columns={hw.columns[0]: 'SID'})
                    hw['SID'] = hw['SID'].astype(str).str.strip()
                    # 未完成 → 成绩0（旧逻辑）
                    max_suffix = 0
                    for col in hw.columns:
                        m = re.search(r'\.(\d+)$', str(col))
                        if m:
                            max_suffix = max(max_suffix, int(m.group(1)))
                    for i in range(max_suffix + 1):
                        sfx = f'.{i}' if i > 0 else ''
                        gc, sc = f'成绩{sfx}', f'状态{sfx}'
                        if gc in hw.columns:
                            hw[gc] = pd.to_numeric(hw[gc], errors='coerce').fillna(0)
                            if sc in hw.columns:
                                hw.loc[hw[sc] == '未完成', gc] = 0.0
                    tcols = [c for c in hw.columns if '提交时间' in str(c) and c != 'SID']
                    gcols = [c for c in hw.columns if str(c).startswith('成绩') and c != 'SID']
                    res = hw[['SID']].copy()
                    for i, c in enumerate(tcols):
                        res[f'作业完成时间.{i}'] = hw[c].apply(convert_to_timestamp)
                    for i, c in enumerate(gcols):
                        res[f'作业成绩.{i}'] = pd.to_numeric(hw[c], errors='coerce').fillna(0)
                    student_df = student_df.merge(res, on='SID', how='left')
            except Exception as e:
                log(f"    [WARN] {fn} 作业: {e}")

        # ---- 5. 音视频观看详情 ----
        if "音视频观看详情" in xls:
            try:
                av = pd.read_excel(fp, sheet_name="音视频观看详情", skiprows=2)
                av.dropna(axis=1, thresh=1, inplace=True)
                av = av.rename(columns={av.columns[0]: 'SID'})
                av['SID'] = av['SID'].astype(str).str.strip()
                rcols = [c for c in av.columns if '反刍比' in str(c) and c != 'SID']
                wcols = [c for c in av.columns if '观看时长' in str(c) and c != 'SID']
                res = av[['SID']].copy()
                for i, c in enumerate(rcols):
                    res[f'反刍比.{i}'] = pd.to_numeric(
                        av[c].astype(str).str.rstrip('%'), errors='coerce').fillna(0) / 100
                for i, c in enumerate(wcols):
                    res[f'观看时长.{i}'] = pd.to_numeric(
                        av[c].astype(str).str.replace('分钟', '').str.replace('秒', ''),
                        errors='coerce').fillna(0)
                student_df = student_df.merge(res, on='SID', how='left')
            except Exception as e:
                log(f"    [WARN] {fn} 音视频: {e}")

        # ---- 6. 讨论 ----
        for dsn in ["讨论参与详情", "讨论统计", "讨论详情"]:
            if dsn in xls:
                try:
                    raw = pd.read_excel(fp, sheet_name=dsn, header=None)
                    h_row = 0
                    for i in range(min(6, len(raw))):
                        vals = raw.iloc[i].astype(str).values
                        if any(k in str(v) for v in vals for k in ['发表', '回复', '赞', '话题']):
                            h_row = i
                            break
                    d = pd.read_excel(fp, sheet_name=dsn, header=h_row)
                    d.dropna(axis=1, thresh=1, inplace=True)
                    d = d.rename(columns={d.columns[0]: 'SID'})
                    d['SID'] = d['SID'].astype(str).str.strip()
                    d.columns = [str(c).replace('\n', '').strip() for c in d.columns]
                    res = d[['SID']].copy()
                    found = False
                    for col in d.columns:
                        if col == 'SID':
                            continue
                        cs = str(col)
                        target = None
                        if ('总' in cs and '讨论' in cs) or cs == '讨论数':
                            target = '总讨论数'
                        elif '发表' in cs or '发起' in cs or '话题' in cs:
                            target = '发表讨论'
                        elif '回复' in cs and '话题' not in cs:
                            target = '回复讨论'
                        elif '赞' in cs:
                            target = '获赞数'
                        if target and target not in res.columns:
                            res[target] = pd.to_numeric(d[col], errors='coerce').fillna(0)
                            found = True
                    if found:
                        student_df = student_df.merge(res, on='SID', how='left')
                    break
                except Exception as e:
                    log(f"    [WARN] {fn} 讨论: {e}")

        frames.append(student_df)

        # ---- 7. MOOCgrade ----
        for gs in ["成绩详情", "综合成绩", "综合成绩（各权重项百分制得分）"]:
            if gs in xls:
                try:
                    g = xls[gs].copy()
                    sc = find_sid_column(g)
                    if sc:
                        gr = pd.DataFrame()
                        gr['SID'] = g[sc].astype(str).str.strip()
                        gr['MOOCgrade'] = 0
                        for col in g.columns:
                            if '综合成绩' in str(col) and col != sc:
                                gr['MOOCgrade'] = pd.to_numeric(g[col], errors='coerce').fillna(0)
                                break
                        grades.append(gr)
                except Exception:
                    pass
                break

    if not frames:
        return pd.DataFrame()

    result = pd.concat(frames, ignore_index=True)
    result = result.groupby('SID').first().reset_index()
    result = result.fillna(0)

    # 时间惩罚（年级层面，与旧管线一致）
    tcols = [c for c in result.columns if '完成时间' in str(c) and c != 'SID']
    result = apply_penalty(result, tcols)

    if grades:
        g_all = pd.concat(grades, ignore_index=True).groupby('SID').first().reset_index()
        result = result.merge(g_all, on='SID', how='left')
    result = result.fillna(0)

    for dc in ['总讨论数', '发表讨论', '回复讨论', '获赞数']:
        if dc not in result.columns:
            result[dc] = 0

    # 作业总成绩
    hgc = sorted([c for c in result.columns if c.startswith('作业成绩.')],
                 key=lambda x: int(x.split('.')[-1]) if x.split('.')[-1].isdigit() else 0)
    result['作业总成绩'] = result[hgc].sum(axis=1) if hgc else 0

    return result


# ============================================================
# 线下考试数据（2020-2023）
# ============================================================

def extract_offline_2020_2021(year, log):
    """2020/2021：线下xlsx，sheets=周考+期末。返回 (用时排名原始表, offlinegrade表)"""
    folder = os.path.join(C.WN, f"data{year}", "offline")
    raw_frames, grade_frames = [], []
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith('.xlsx'):
            continue
        fp = os.path.join(folder, fn)
        try:
            xls = pd.ExcelFile(fp)
            keys = (["第1次周考", "第2次周考", "第3次周考", "第4次周考", "期末考试"]
                    if year == 2020 else xls.sheet_names)
            sheets = {k: pd.read_excel(fp, sheet_name=k) for k in keys if k in xls.sheet_names}
            if len(sheets) < 4:
                log(f"    [WARN] {fn} sheets不足: {list(sheets)}")
                continue

            # 原始列（用时/排名/应试人数），用于master保留
            raw = None
            for k, d in sheets.items():
                keep = ['SID']
                for c in d.columns:
                    if c in ('考试学生总用时含罚时', '学生排名', '考试应试人数'):
                        keep.append(c)
                sub = d[keep].drop_duplicates(subset=['SID'])
                sub = sub.rename(columns={
                    '考试学生总用时含罚时': f'考试学生总用时含罚时_{k}',
                    '学生排名': f'学生排名_{k}',
                    '考试应试人数': f'考试应试人数_{k}'})
                raw = sub if raw is None else raw.merge(sub, on='SID', how='inner')
            if raw is not None:
                raw_frames.append(raw)

            # offlinegrade：周考均次（2020取第2/3/4次；2021取前3个sheet）+ 期末排名
            if year == 2020:
                wk = ['第2次周考', '第3次周考', '第4次周考']
                fin = sheets['期末考试']
            else:
                wk = keys[:3]
                fin = sheets[keys[3]]
            mg = None
            for i, k in enumerate(wk):
                sub = sheets[k][['SID', '学生排名']].rename(columns={'学生排名': f'排名{i}'})
                mg = sub if mg is None else mg.merge(sub, on='SID', how='inner')
            mg['周考均次'] = mg[[f'排名{i}' for i in range(len(wk))]].mean(axis=1)
            g = fin[['SID', '学生排名', '考试应试人数']].rename(
                columns={'学生排名': '期末排名'}).merge(mg[['SID', '周考均次']], on='SID', how='inner')
            whole = g['考试应试人数'].iloc[0]
            g['offlinegrade'] = g.apply(
                lambda r: computegrade(r['周考均次'], r['期末排名'], whole), axis=1)
            grade_frames.append(g[['SID', 'offlinegrade', '期末排名']])
        except Exception as e:
            log(f"    [WARN] {fn}: {e}")

    raw_all = (pd.concat(raw_frames).groupby('SID').first().reset_index()
               if raw_frames else pd.DataFrame())
    grade_all = (pd.concat(grade_frames).drop_duplicates(subset=['SID'], keep='last')
                 if grade_frames else pd.DataFrame())
    return raw_all, grade_all


def extract_offline_2223(year, log):
    """2022/2023：学院线下融合xlsx（排名列名不同）"""
    folder = os.path.join(C.WN, f"data{year}", "offline")
    raw_frames, grade_frames = [], []
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith('.xlsx'):
            continue
        fp = os.path.join(folder, fn)
        try:
            xls = pd.ExcelFile(fp)
            keys = xls.sheet_names
            sheets = {k: pd.read_excel(fp, sheet_name=k) for k in keys}
            if len(sheets) < 4:
                log(f"    [WARN] {fn} sheets不足")
                continue

            raw = None
            for k, d in sheets.items():
                keep = ['SID']
                for c in d.columns:
                    if c in ('答题总用时', '排名', '考试应试人数'):
                        keep.append(c)
                sub = d[keep].drop_duplicates(subset=['SID'])
                sub = sub.rename(columns={
                    '答题总用时': f'考试学生总用时含罚时_{k}',
                    '排名': f'学生排名_{k}',
                    '考试应试人数': f'考试应试人数_{k}'})
                raw = sub if raw is None else raw.merge(sub, on='SID', how='inner')
            if raw is not None:
                raw_frames.append(raw)

            wk = keys[:3]
            fin = sheets[keys[3]]
            mg = None
            for i, k in enumerate(wk):
                sub = sheets[k][['SID', '排名']].rename(columns={'排名': f'排名{i}'})
                mg = sub if mg is None else mg.merge(sub, on='SID', how='inner')
            mg['周考均次'] = mg[[f'排名{i}' for i in range(len(wk))]].mean(axis=1)
            g = fin[['SID', '排名', '考试应试人数']].rename(
                columns={'排名': '期末排名'}).merge(mg[['SID', '周考均次']], on='SID', how='inner')
            whole = g['考试应试人数'].iloc[0]
            g['offlinegrade'] = g.apply(
                lambda r: computegrade(r['周考均次'], r['期末排名'], whole), axis=1)
            grade_frames.append(g[['SID', 'offlinegrade', '期末排名']])
        except Exception as e:
            log(f"    [WARN] {fn}: {e}")

    raw_all = (pd.concat(raw_frames).groupby('SID').first().reset_index()
               if raw_frames else pd.DataFrame())
    grade_all = (pd.concat(grade_frames).drop_duplicates(subset=['SID'], keep='last')
                 if grade_frames else pd.DataFrame())
    return raw_all, grade_all


def extract_finalgrade_2223(year, log):
    """2022/2023 finalgrade：班级/平时/实验/期末/总成绩（仅作特征保留，不用于grade）"""
    folder = os.path.join(C.WN, f"data{year}", "finalgrade")
    frames = []
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith('.xlsx'):
            continue
        try:
            df = pd.read_excel(os.path.join(folder, fn))
            cols = ['SID'] + [c for c in ['班级', '平时成绩', '实验成绩', '期末成绩', '总成绩']
                              if c in df.columns]
            sub = df[cols].copy()
            sub.columns = ['SID'] + [f'{c}_fg' for c in cols[1:]]
            frames.append(sub.drop_duplicates(subset=['SID']))
        except Exception as e:
            log(f"    [WARN] {fn}: {e}")
    return pd.concat(frames).drop_duplicates(subset=['SID'], keep='last') if frames else pd.DataFrame()


# ============================================================
# 2024/2025 学校最终成绩单
# ============================================================

def _clean_id(val):
    s = str(val)
    return s[:-2] if s.endswith('.0') else s


def extract_official_grade(year, log):
    """学校-理论课-最终成绩单 → SID=sha256(姓名+学号), grade=总成绩"""
    folder = os.path.join(C.WN, f"成绩单{year}")
    frames = []
    for fn in sorted(os.listdir(folder)):
        if not fn.endswith('.xlsx') or fn.startswith('~$'):
            continue
        fp = os.path.join(folder, fn)
        try:
            raw = pd.read_excel(fp, header=None, nrows=15)
            hidx = 0
            for i in range(min(15, len(raw))):
                vals = raw.iloc[i].astype(str).tolist()
                if '学号' in vals and any('总成绩' in v for v in vals):
                    hidx = i
                    break
            df = pd.read_excel(fp, header=hidx)

            def find_exact(keywords):
                for c in df.columns:
                    if str(c).strip() in keywords:
                        return c
                for c in df.columns:
                    if any(k in str(c) for k in keywords):
                        return c
                return None
            name_c, id_c, grade_c = find_exact(['姓名']), find_exact(['学号']), find_exact(['总成绩'])
            if not all([name_c, id_c, grade_c]):
                log(f"    [WARN] {fn} 列缺失: 姓名{name_c}/学号{id_c}/总成绩{grade_c}")
                continue
            sub = pd.DataFrame()
            sub['SID'] = [
                hashmod.sha256_hash_string(str(n) + _clean_id(i))
                if str(n) + _clean_id(i) not in ('nannan', 'NoneNone') else None
                for n, i in zip(df[name_c], df[id_c])]
            sub['grade'] = pd.to_numeric(df[grade_c], errors='coerce').fillna(0)
            sub = sub.dropna(subset=['SID']).drop_duplicates(subset=['SID'], keep='last')
            frames.append(sub)
            log(f"    {fn}: {len(sub)}人")
        except Exception as e:
            log(f"    [WARN] {fn}: {e}")
    return pd.concat(frames).drop_duplicates(subset=['SID'], keep='last') if frames else pd.DataFrame()


# ============================================================
# 主流程
# ============================================================

def build_master(year, log):
    log(f"\n{'='*60}\n===== {year} =====")
    mooc = extract_mooc_year(year, log)
    log(f"  MOOC提取: {mooc.shape[0]}学生 × {mooc.shape[1]}列")

    master = mooc

    if year in (2020, 2021, 2022, 2023):
        raw_off, grade_off = ((extract_offline_2020_2021 if year in (2020, 2021)
                               else extract_offline_2223)(year, log))
        log(f"  线下原始: {raw_off.shape[0]}人, offlinegrade: {grade_off.shape[0]}人")
        if not raw_off.empty:
            master = master.merge(raw_off, on='SID', how='left')
        # grade = MOOC*0.4 + offline（缺失→0，方案B下视为挂科）
        master = master.merge(
            grade_off[['SID', 'offlinegrade', '期末排名']], on='SID', how='left')
        master['offlinegrade'] = master['offlinegrade'].fillna(0)
        master['期末排名'] = master['期末排名'].fillna(0)
        master['grade'] = master['MOOCgrade'] * 0.4 + master['offlinegrade']
        master['grade_source'] = np.where(master['SID'].isin(grade_off['SID']), 'computed', 'missing')
        if year in (2022, 2023):
            fg = extract_finalgrade_2223(year, log)
            log(f"  finalgrade: {fg.shape[0]}人")
            if not fg.empty:
                master = master.merge(fg, on='SID', how='left')
                for c in master.columns:
                    if c.endswith('_fg'):
                        master[c] = master[c].fillna(0)
    else:
        official = extract_official_grade(year, log)
        log(f"  官方成绩单: {official.shape[0]}人")
        master = master.merge(official, on='SID', how='left')
        master['grade'] = master['grade'].fillna(0)
        master['grade_source'] = np.where(master['SID'].isin(official['SID']), 'official', 'missing')

    master['grade'] = pd.to_numeric(master['grade'], errors='coerce').fillna(0)
    # 方案B：grade<60（含0）→ 1
    master['grade_label'] = (master['grade'] < C.PASS_LINE).astype(int)
    master.insert(1, 'year', year)

    # 数值清洗
    for c in master.columns:
        if c not in ('SID', 'grade_source'):
            master[c] = pd.to_numeric(master[c], errors='coerce').fillna(0)
    master = master.replace([np.inf, -np.inf], 0)

    return master


def compare_with_old(year, master, log):
    """与旧updated文件对照"""
    p = os.path.join(C.OLD_MERGED_DIR, f"Merged_{year}_全特征_updated.csv")
    if not os.path.exists(p):
        log(f"  [对照] 旧文件缺失")
        return
    old = pd.read_csv(p)
    old_sids, new_sids = set(old['SID']), set(master['SID'])
    inter = old_sids & new_sids
    log(f"  [对照] 旧{len(old_sids)}人 vs 新{len(new_sids)}人, 交集{len(inter)}人")
    j = master[master['SID'].isin(inter)][['SID', 'grade']].merge(
        old[['SID', 'grade']], on='SID', suffixes=('_new', '_old'))
    same = (abs(j['grade_new'] - j['grade_old']) < 0.01).sum()
    close = (abs(j['grade_new'] - j['grade_old']) < 1.01).sum()
    log(f"  [对照] grade完全一致: {same}/{len(j)}, ±1内: {close}/{len(j)}")
    lb_new = master['grade_label'].value_counts().to_dict()
    lb_old = old['grade_label'].value_counts().to_dict()
    log(f"  [对照] 新label分布: {lb_new} | 旧label分布: {lb_old}")


def main():
    os.makedirs(C.MASTER_DIR, exist_ok=True)
    os.makedirs(C.REPORT_DIR, exist_ok=True)
    log_lines = []

    def log(s=''):
        print(s)
        log_lines.append(str(s))

    log("=" * 60)
    log("统一数据重建 Step1：原始特征全量提取")
    log(f"时间: {pd.Timestamp.now()}")
    log("=" * 60)

    summary = []
    for year in C.YEARS:
        master = build_master(year, log)
        out = os.path.join(C.MASTER_DIR, f"master_{year}.csv")
        master.to_csv(out, index=False, encoding='utf-8-sig')
        log(f"  保存: {out} ({master.shape[0]}×{master.shape[1]})")

        n1 = int((master['grade_label'] == 1).sum())
        summary.append({
            'year': year, 'students': len(master), 'cols': master.shape[1],
            'fail_B': n1, 'fail_rate': round(n1 / len(master), 4),
            'grade_missing': int((master['grade_source'] == 'missing').sum()),
            'grade_zero': int((master['grade'] == 0).sum()),
        })
        compare_with_old(year, master, log)

    log("\n===== 汇总 =====")
    log(pd.DataFrame(summary).to_string(index=False))

    with open(os.path.join(C.REPORT_DIR, 'step1_extract_log.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(log_lines))
    with open(os.path.join(C.REPORT_DIR, 'step1_summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print("\n[Step1 DONE]")


if __name__ == '__main__':
    main()
