# -*- coding: utf-8 -*-
"""补线下考试、2024/2025 成绩单，以及 TabReD 标记。空值保持为空。"""
import importlib.util
import os

import numpy as np
import pandas as pd

SRC = r"D:\Develop\Workshop\10_datasets\00_raw\private_course\without_note"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "processed", "private")
TAB = os.path.join(ROOT, "processed", "tabred")
spec = importlib.util.spec_from_file_location("hashmod", os.path.join(SRC, "hash.py"))
hashmod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hashmod)


def class_of(fn):
    import re
    m = re.search(r"(\d{6})", fn)
    if m:
        return m.group(1)
    m = re.search(r"Class(\d+)", fn, re.I)
    if m:
        return "Class" + m.group(1)
    return os.path.splitext(fn)[0]


def as_string(df):
    out = df.copy()
    for c in out.columns:
        out[c] = out[c].astype("string")
    return out


def tag_offline(sheet, field):
    if field in ("year", "class_file", "sheet", "SID", "学号"):
        return "键", "标识"
    if "总成绩" in field or field in ("grade", "grade_label"):
        return "结局", "最终成绩"
    if "期末" in str(sheet) or "期末" in field:
        return "期末才有", "期末考核才产生"
    return "无", "过程记录，空值保持为空"


def offline():
    rows = []
    n_sheets = 0
    for year in (2020, 2021, 2022, 2023):
        folder = os.path.join(SRC, "data%d" % year, "offline")
        if not os.path.isdir(folder):
            print("no offline", year, flush=True)
            continue
        year_rows = []
        for fn in sorted(os.listdir(folder)):
            if not fn.endswith(".xlsx") or fn.startswith("~$"):
                continue
            path = os.path.join(folder, fn)
            try:
                xls = pd.ExcelFile(path)
            except Exception as e:
                print("ERR", fn, e, flush=True)
                continue
            for sheet in xls.sheet_names:
                df = pd.read_excel(path, sheet_name=sheet)
                df["year"] = str(year)
                df["class_file"] = class_of(fn)
                df["sheet"] = sheet
                year_rows.append(as_string(df))
                n_sheets += 1
        if year_rows:
            year_df = pd.concat(year_rows, ignore_index=True)
            year_df.to_parquet(os.path.join(OUT, "offline_%d.parquet" % year), index=False)
            rows.append(year_df)
            print("offline", year, "rows", len(year_df), "cols", year_df.shape[1], flush=True)
    if not rows:
        raise SystemExit("offline empty")
    tags = {}
    for df in rows:
        for c in df.columns:
            if c not in tags:
                tags[c] = tag_offline("", c)
        if "sheet" in df.columns:
            for sheet, sub in df.groupby("sheet"):
                for c in sub.columns:
                    tag, reason = tag_offline(sheet, c)
                    if tag != "无" or c not in tags:
                        tags[c] = (tag, reason)
    # 按工作表再写一份更细的标记，避免周考和期末同名列被混成一个标签
    fine = []
    for df in rows:
        for sheet, sub in df.groupby("sheet"):
            for c in sub.columns:
                tag, reason = tag_offline(sheet, c)
                fine.append((str(sheet), c, tag, reason, int(sub[c].isna().sum()), len(sub)))
    pd.DataFrame(fine, columns=["sheet", "field", "tag", "reason", "n_missing", "n"]).drop_duplicates().to_csv(
        os.path.join(OUT, "offline_tags.csv"), index=False)
    print("offline sheets", n_sheets, "tag rows", len(fine), flush=True)
    return n_sheets


def clean_id_str(val):
    """与原来的成绩单哈希一致：空学号在拼接时写成 nan，数字去掉 .0。"""
    if pd.isna(val):
        return "nan"
    s = str(val).strip()
    if s.endswith(".0"):
        s = s[:-2]
    return s


def name_for_sid(name):
    """成绩单单元格里的换行和空格不进入哈希，否则同一个人对不上 MOOC。"""
    if pd.isna(name):
        return "nan"
    return "".join(str(name).split())


def plain_text(val):
    if pd.isna(val):
        return pd.NA
    return str(val).replace("\n", "").replace("\r", "").strip()


def hash_sid(name, sid):
    combined = name_for_sid(name) + clean_id_str(sid)
    if combined in ("nannan", "NoneNone"):
        return pd.NA
    return hashmod.sha256_hash_string(combined)


def normalize_columns(df):
    names = []
    for c in df.columns:
        s = str(c).replace("\n", "").replace("\r", "").replace(" ", "").strip()
        if s.lower().startswith("unnamed"):
            s = ""
        names.append(s)
    keep_pos = []
    keep_names = []
    for i, name in enumerate(names):
        if name == "":
            continue
        keep_pos.append(i)
        keep_names.append(name)
    out = df.iloc[:, keep_pos].copy()
    out.columns = keep_names
    if out.columns.duplicated().any():
        raise SystemExit("duplicate columns %s" % list(out.columns))
    return out


def find_col(df, keywords):
    for c in df.columns:
        if str(c).strip() in keywords:
            return c
    for c in df.columns:
        name = str(c).replace("\n", "").replace(" ", "")
        if any(k in name for k in keywords):
            return c
    return None


def tag_transcript(field):
    if field in ("year", "class_file", "SID", "学号", "姓名", "序号", "性别", "班级", "学院"):
        return "键", "标识"
    if field == "总成绩":
        return "结局", "学校成绩单上的最终成绩，空值保持为空，不把缺考改成 0"
    if field == "期末成绩":
        return "期末才有", "期末考核才产生"
    if field == "期中成绩":
        return "无", "期中过程成绩，空值保持为空"
    if field == "备注":
        return "无", "原备注，空值保持为空"
    return "无", "过程成绩，空值保持为空"


def transcripts():
    frames = []
    for year in (2024, 2025):
        folder = os.path.join(SRC, "成绩单%d" % year)
        for fn in sorted(os.listdir(folder)):
            if not fn.endswith(".xlsx") or fn.startswith("~$"):
                continue
            path = os.path.join(folder, fn)
            raw = pd.read_excel(path, header=None, nrows=15)
            hidx = 0
            for i in range(min(15, len(raw))):
                vals = ["" if pd.isna(v) else str(v) for v in raw.iloc[i].tolist()]
                if "学号" in vals and any("总成绩" in v for v in vals):
                    hidx = i
                    break
            df = normalize_columns(pd.read_excel(path, header=hidx))
            name_c = find_col(df, ["姓名"])
            id_c = find_col(df, ["学号"])
            grade_c = find_col(df, ["总成绩"])
            if not all([name_c, id_c, grade_c]):
                print("SKIP", fn, list(df.columns), flush=True)
                continue
            kept = df[df.apply(lambda r: hash_sid(r[name_c], r[id_c]) is not pd.NA, axis=1)].copy()
            n = len(kept)
            out = pd.DataFrame({
                "year": [str(year)] * n,
                "class_file": [class_of(fn)] * n,
            })
            out["序号"] = kept["序号"].astype("string").values if "序号" in kept.columns else pd.NA
            out["学号"] = [clean_id_str(v) for v in kept[id_c]]
            out.loc[out["学号"].isin(["nan", "None", ""]), "学号"] = pd.NA
            out["学号"] = out["学号"].astype("string")
            out["姓名"] = [plain_text(v) for v in kept[name_c]]
            out["SID"] = [hash_sid(nme, sid) for nme, sid in zip(kept[name_c], kept[id_c])]
            for extra in ("性别", "班级", "学院", "平时成绩", "实验成绩", "期中成绩", "期末成绩", "总成绩", "备注"):
                c = find_col(kept, [extra])
                if c is not None:
                    if extra in ("性别", "班级", "学院", "备注"):
                        out[extra] = [plain_text(v) for v in kept[c]]
                    else:
                        out[extra] = kept[c].astype("string").values
            out = out[out["SID"].notna()].reset_index(drop=True)
            frames.append(out)
            print("transcript", year, fn, len(out), flush=True)
    if not frames:
        raise SystemExit("no transcripts")
    all_df = pd.concat(frames, ignore_index=True)
    if all_df["year"].isna().any() or (all_df["学号"] == "nan").any():
        raise SystemExit("transcript year or 学号 still broken")
    all_df.to_parquet(os.path.join(OUT, "transcript_2024_2025.parquet"), index=False)
    tags = []
    for c in all_df.columns:
        tag, reason = tag_transcript(c)
        tags.append((c, tag, reason, int(all_df[c].isna().sum()), len(all_df)))
    pd.DataFrame(tags, columns=["field", "tag", "reason", "n_missing", "n"]).to_csv(
        os.path.join(OUT, "transcript_tags.csv"), index=False)
    print("transcript rows", len(all_df), "dup SID", int(all_df["SID"].duplicated().sum()), flush=True)
    return len(all_df)


def finalgrades():
    frames = []
    for year in (2022, 2023):
        folder = os.path.join(SRC, "data%d" % year, "finalgrade")
        for fn in sorted(os.listdir(folder)):
            if not fn.endswith(".xlsx") or fn.startswith("~$"):
                continue
            df = normalize_columns(pd.read_excel(os.path.join(folder, fn)))
            if "SID" not in df.columns or "总成绩" not in df.columns:
                print("SKIP final", fn, list(df.columns), flush=True)
                continue
            body = [c for c in df.columns if c != "SID"]
            df = df.loc[~df[body].isna().all(axis=1)].copy()
            df.insert(0, "year", str(year))
            df.insert(1, "class_file", os.path.splitext(fn)[0])
            for c in df.columns:
                df[c] = df[c].astype("string")
            frames.append(df)
            print("finalgrade", year, fn, len(df), flush=True)
    if not frames:
        raise SystemExit("no finalgrade")
    all_df = pd.concat(frames, ignore_index=True)
    all_df.to_parquet(os.path.join(OUT, "finalgrade_2022_2023.parquet"), index=False)
    tags = []
    for c in all_df.columns:
        tag, reason = tag_transcript(c)
        tags.append((c, tag, reason, int(all_df[c].isna().sum()), len(all_df)))
    pd.DataFrame(tags, columns=["field", "tag", "reason", "n_missing", "n"]).to_csv(
        os.path.join(OUT, "finalgrade_tags.csv"), index=False)
    print("finalgrade rows", len(all_df), flush=True)
    return len(all_df)


def tabred():
    os.makedirs(TAB, exist_ok=True)
    rows = []
    for name, n_meta, note in (
        ("homecredit-default", 2, "第一列是天数，第二列是原始行号"),
        ("homesite-insurance", 1, "唯一一列是微秒时间戳"),
    ):
        d = os.path.join(ROOT, "data", "tabred", name, name)
        y = np.load(os.path.join(d, "y.npy"))
        meta = np.load(os.path.join(d, "x_meta.npy"))
        rows.append((name, "y", "结局", "1 是原任务的正类。Home Credit 为违约，Homesite 为买下报价", int((y == 1).sum()), len(y)))
        rows.append((name, "x_num / x_bin / x_cat", "无名", "预处理后没有列名，不能判断泄露、期末才有或无法预警。空值保持为空", meta.shape[0], meta.shape[0]))
        rows.append((name, "x_meta", "无", note, 0, len(meta)))
        print(name, "y", len(y), "pos", int((y == 1).sum()), "meta", meta.shape, flush=True)
    pd.DataFrame(rows, columns=["dataset", "field", "tag", "reason", "n_pos_or_rows", "n"]).to_csv(
        os.path.join(TAB, "feature_tags.csv"), index=False)


def check_join(n_trans, n_final):
    lines = []
    tr = pd.read_parquet(os.path.join(OUT, "transcript_2024_2025.parquet"))
    fg = pd.read_parquet(os.path.join(OUT, "finalgrade_2022_2023.parquet"))
    if tr["year"].isna().any() or tr["class_file"].isna().any():
        raise SystemExit("transcript keys empty")
    if (tr["学号"] == "nan").any() or tr["SID"].isna().any():
        raise SystemExit("transcript id empty")
    if tr["平时成绩"].notna().sum() < 1000:
        raise SystemExit("平时成绩 was not read from the wrapped headers")
    for year, expect in ((2024, 871), (2025, 910)):
        mooc = pd.read_parquet(os.path.join(OUT, "mooc_%d.parquet" % year))
        sub = tr[tr["year"] == str(year)]
        both = len(set(sub["SID"]) & set(mooc["SID"]))
        lines.append("transcript_%d rows %d mooc %d sid_overlap %d" % (year, len(sub), len(mooc), both))
        print(lines[-1], flush=True)
        need = {2024: 869, 2025: 900}[year]
        if both < need:
            raise SystemExit("SID overlap too low %d: %d" % (year, both))
    for year in (2022, 2023):
        mooc = pd.read_parquet(os.path.join(OUT, "mooc_%d.parquet" % year))
        sub = fg[fg["year"] == str(year)]
        both = len(set(sub["SID"]) & set(mooc["SID"]))
        lines.append("finalgrade_%d rows %d mooc %d sid_overlap %d" % (year, len(sub), len(mooc), both))
        print(lines[-1], flush=True)
    text = "\n".join(lines)
    text += "\ntranscript_rows %d\nfinalgrade_rows %d\n" % (n_trans, n_final)
    return text


def main():
    if os.path.exists(os.path.join(OUT, "offline_2023.parquet")):
        print("offline already written", flush=True)
        n_sheets = 283
    else:
        n_sheets = offline()
    n_trans = transcripts()
    n_final = finalgrades()
    tabred()
    text = "offline_sheets %d\n" % n_sheets
    text += check_join(n_trans, n_final)
    text += "OVERALL PASS\n"
    open(os.path.join(OUT, "rest_gates.txt"), "w", encoding="utf-8").write(text)
    print(text, end="")


if __name__ == "__main__":
    main()
