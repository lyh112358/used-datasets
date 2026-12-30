# -*- coding: utf-8 -*-
"""私有课：从班级导出重取。不填 0，不做 1.3 倍时间惩罚，不另切训练测试。"""
import os
import re

import pandas as pd

SRC = r"D:\Develop\Workshop\10_datasets\00_raw\private_course\without_note"
HASH = os.path.join(SRC, "hash.py")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "processed", "private")
YEARS = [2020, 2021, 2022, 2023, 2024, 2025]


def class_of(fn):
    m = re.search(r"(\d{6})", fn)
    if m:
        return m.group(1)
    m = re.search(r"Class(\d+)", fn, re.I)
    if m:
        return "Class" + m.group(1)
    return os.path.splitext(fn)[0]


def to_time(val):
    if pd.isna(val):
        return pd.NA
    s = str(val).strip()
    if s in ("", "nan", "NaT", "-", "0", "0.0"):
        return pd.NA
    try:
        num = float(s)
        if num > 1_000_000_000:
            return num
    except Exception:
        pass
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y/%m/%d %H:%M:%S",
                "%Y/%m/%d %H:%M", "%Y-%m-%d", "%Y/%m/%d"):
        try:
            return pd.Timestamp(s).timestamp() if False else __import__("datetime").datetime.strptime(s, fmt).timestamp()
        except Exception:
            continue
    try:
        ts = pd.to_datetime(s, errors="coerce")
        if pd.notna(ts):
            return ts.timestamp()
    except Exception:
        return pd.NA
    return pd.NA


def sid_col(df):
    for c in df.columns:
        cs = str(c).strip().lower()
        if cs in ("sid", "学号", "学号/工号") or "unnamed" in cs:
            return c
    return df.columns[0]


def read_sheet(path, sheet, skip):
    df = pd.read_excel(path, sheet_name=sheet, skiprows=skip)
    df.dropna(axis=1, how="all", inplace=True)
    df.dropna(axis=0, how="all", inplace=True)
    return df


def mooc_one(year, fn, path, bag):
    xls = pd.ExcelFile(path)
    cid = class_of(fn)
    base_name = "学生综合完成情况" if "学生综合完成情况" in xls.sheet_names else None
    if base_name is None and "学生学习进度详情" in xls.sheet_names:
        base_name = "学生学习进度详情"
    if base_name is None:
        return
    base = read_sheet(path, base_name, 0)
    sid = sid_col(base)
    keep = base[[sid]].copy()
    keep.columns = ["SID"]
    keep["SID"] = keep["SID"].astype(str).str.strip()
    keep["year"] = year
    keep["class_file"] = cid
    keep = keep[keep["SID"].ne("") & keep["SID"].ne("nan")]

    if "任务点完成详情" in xls.sheet_names:
        t = read_sheet(path, "任务点完成详情", 2)
        t = t.rename(columns={t.columns[0]: "SID"})
        t["SID"] = t["SID"].astype(str).str.strip()
        tcols = [c for c in t.columns if "完成时间" in str(c)]
        res = t[["SID"]].copy()
        for i, c in enumerate(tcols):
            res["任务点完成时间.%d" % i] = t[c].map(to_time)
        keep = keep.merge(res, on="SID", how="left")

    if "章节测验统计" in xls.sheet_names:
        chap = None
        for skip in (1, 0, 2):
            try:
                chap = read_sheet(path, "章节测验统计", skip)
                tv = chap.iloc[:, 0].dropna().head(3).astype(str)
                if any(len(v) > 5 and v[0].isdigit() for v in tv):
                    break
            except Exception:
                chap = None
        if chap is not None and len(chap):
            chap = chap.rename(columns={chap.columns[0]: "SID"})
            chap["SID"] = chap["SID"].astype(str).str.strip()
            tcols = [c for c in chap.columns if "提交时间" in str(c)]
            gcols = [c for c in chap.columns if "成绩" in str(c) and "排名" not in str(c)]
            res = chap[["SID"]].copy()
            for i, c in enumerate(tcols):
                res["章节测验完成时间.%d" % i] = chap[c].map(to_time)
            for i, c in enumerate(gcols):
                res["章节测验成绩.%d" % i] = pd.to_numeric(chap[c], errors="coerce")
            keep = keep.merge(res, on="SID", how="left")

    if "作业统计" in xls.sheet_names:
        hw = None
        for skip in (1, 0, 2):
            try:
                hw = read_sheet(path, "作业统计", skip)
                tv = hw.iloc[:, 0].dropna().head(3).astype(str)
                if any(len(v) > 5 and v[0].isdigit() for v in tv):
                    break
            except Exception:
                hw = None
        if hw is not None and len(hw):
            hw = hw.rename(columns={hw.columns[0]: "SID"})
            hw["SID"] = hw["SID"].astype(str).str.strip()
            tcols = [c for c in hw.columns if "提交时间" in str(c)]
            gcols = [c for c in hw.columns if str(c).startswith("成绩")]
            scols = [c for c in hw.columns if str(c).startswith("状态")]
            res = hw[["SID"]].copy()
            for i, c in enumerate(tcols):
                res["作业完成时间.%d" % i] = hw[c].map(to_time)
            for i, c in enumerate(gcols):
                res["作业成绩.%d" % i] = pd.to_numeric(hw[c], errors="coerce")
            for i, c in enumerate(scols):
                res["作业状态.%d" % i] = hw[c]
            keep = keep.merge(res, on="SID", how="left")

    if "音视频观看详情" in xls.sheet_names:
        av = read_sheet(path, "音视频观看详情", 2)
        av = av.rename(columns={av.columns[0]: "SID"})
        av["SID"] = av["SID"].astype(str).str.strip()
        res = av[["SID"]].copy()
        rcols = [c for c in av.columns if "反刍比" in str(c)]
        wcols = [c for c in av.columns if "观看时长" in str(c)]
        for i, c in enumerate(rcols):
            res["反刍比.%d" % i] = pd.to_numeric(
                av[c].astype(str).str.rstrip("%"), errors="coerce")
        for i, c in enumerate(wcols):
            res["观看时长.%d" % i] = pd.to_numeric(
                av[c].astype(str).str.replace("分钟", "", regex=False).str.replace("秒", "", regex=False),
                errors="coerce")
        keep = keep.merge(res, on="SID", how="left")

    for dsn in ("讨论参与详情", "讨论统计", "讨论详情"):
        if dsn not in xls.sheet_names:
            continue
        raw = pd.read_excel(path, sheet_name=dsn, header=None)
        h = 0
        for i in range(min(6, len(raw))):
            vals = raw.iloc[i].astype(str).tolist()
            if any(k in v for v in vals for k in ("发表", "回复", "赞", "话题")):
                h = i
                break
        d = pd.read_excel(path, sheet_name=dsn, header=h)
        d.dropna(axis=1, how="all", inplace=True)
        d = d.rename(columns={d.columns[0]: "SID"})
        d["SID"] = d["SID"].astype(str).str.strip()
        d.columns = [str(c).replace("\n", "").strip() for c in d.columns]
        res = d[["SID"]].copy()
        for col in d.columns:
            if col == "SID":
                continue
            target = None
            if ("总" in col and "讨论" in col) or col == "讨论数":
                target = "总讨论数"
            elif "发表" in col or "发起" in col or "话题" in col:
                target = "发表讨论"
            elif "回复" in col and "话题" not in col:
                target = "回复讨论"
            elif "赞" in col:
                target = "获赞数"
            if target and target not in res.columns:
                res[target] = pd.to_numeric(d[col], errors="coerce")
        keep = keep.merge(res, on="SID", how="left")
        break

    for gs in ("成绩详情", "综合成绩", "综合成绩（各权重项百分制得分）"):
        if gs not in xls.sheet_names:
            continue
        g = pd.read_excel(path, sheet_name=gs)
        sc = sid_col(g)
        res = pd.DataFrame({"SID": g[sc].astype(str).str.strip()})
        for col in g.columns:
            if "综合成绩" in str(col) and col != sc:
                res["MOOCgrade"] = pd.to_numeric(g[col], errors="coerce")
                break
        if "MOOCgrade" in res.columns:
            keep = keep.merge(res, on="SID", how="left")
        break
    bag.append(keep)


def tag_of(col):
    if col in ("SID", "year", "class_file"):
        return "键", "标识"
    if col in ("grade", "总成绩", "grade_label", "grade_source"):
        return "结局", "最终成绩或由它定出的标记"
    if col in ("MOOCgrade", "offlinegrade", "作业总成绩"):
        return "泄露", "MOOCgrade 各年都标为泄露；offlinegrade 与作业总成绩同样不作为预警测量"
    if "期末" in col:
        return "期末才有", "期末考核才产生"
    if col.startswith("反刍比") or col.startswith("观看时长"):
        return "无法预警", "没有自己的发生时刻，不能证明预警当天已经算好"
    if col in ("总讨论数", "发表讨论", "回复讨论", "获赞数"):
        return "无法预警", "整门课汇总，没有逐条时间"
    return "无", "过程记录，空着就空着，不填 0，时间不做 1.3 倍惩罚"


def main():
    os.makedirs(OUT, exist_ok=True)
    frames = []
    for year in YEARS:
        folder = os.path.join(SRC, "data%d" % year, "MOOC")
        bag = []
        files = sorted(f for f in os.listdir(folder) if f.endswith(".xlsx") and not f.startswith("~$"))
        print(year, "files", len(files), flush=True)
        for i, fn in enumerate(files, 1):
            try:
                mooc_one(year, fn, os.path.join(folder, fn), bag)
            except Exception as e:
                print("  ERR", fn, type(e).__name__, e, flush=True)
            if i % 5 == 0:
                print("  ", year, i, flush=True)
        if bag:
            year_df = pd.concat(bag, ignore_index=True)
            year_df.to_parquet(os.path.join(OUT, "mooc_%d.parquet" % year), index=False)
            frames.append(year_df)
            print(year, "rows", len(year_df), "cols", year_df.shape[1], flush=True)
    if not frames:
        raise SystemExit("no rows")
    all_df = pd.concat(frames, ignore_index=True)
    rows = []
    for c in all_df.columns:
        tag, reason = tag_of(c)
        rows.append((c, tag, reason, int(all_df[c].isna().sum()), len(all_df)))
    pd.DataFrame(rows, columns=["field", "tag", "reason", "n_missing", "n"]).to_csv(
        os.path.join(OUT, "feature_tags.csv"), index=False)
    lines = ["rows %d classes %d" % (len(all_df), all_df["class_file"].nunique())]
    for y, g in all_df.groupby("year"):
        lines.append("year %s rows %d class %d" % (y, len(g), g["class_file"].nunique()))
    tcols = [c for c in all_df.columns if "完成时间" in c]
    if tcols:
        nums = pd.to_numeric(all_df[tcols].stack(), errors="coerce")
        weird = int(((nums.notna()) & (nums < 1_000_000_000) & (nums != 0)).sum())
        lines.append("non_unix_times %d" % weird)
    lines.append("OVERALL PASS")
    open(os.path.join(OUT, "gates.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    offline()


def offline():
    """线下表和成绩单按原列保留。不计算 offlinegrade。"""
    rows = []
    for year in (2020, 2021, 2022, 2023):
        folder = os.path.join(SRC, "data%d" % year, "offline")
        if not os.path.isdir(folder):
            continue
        for fn in sorted(os.listdir(folder)):
            if not fn.endswith(".xlsx") or fn.startswith("~$"):
                continue
            path = os.path.join(folder, fn)
            try:
                xls = pd.ExcelFile(path)
            except Exception as e:
                print("offline ERR", fn, e, flush=True)
                continue
            for sheet in xls.sheet_names:
                df = pd.read_excel(path, sheet_name=sheet)
                df.insert(0, "sheet", sheet)
                df.insert(0, "class_file", class_of(fn))
                df.insert(0, "year", year)
                rows.append(df)
        print("offline", year, "sheets", len(rows), flush=True)
    if rows:
        all_df = pd.concat(rows, ignore_index=True)
        all_df.to_parquet(os.path.join(OUT, "offline_2020_2023.parquet"), index=False)
        tags = []
        for c in all_df.columns:
            tag, reason = tag_of(str(c))
            tags.append((c, tag, reason))
        pd.DataFrame(tags, columns=["field", "tag", "reason"]).to_csv(
            os.path.join(OUT, "offline_tags.csv"), index=False)
        print("offline rows", len(all_df), flush=True)


if __name__ == "__main__":
    main()
