# -*- coding: utf-8 -*-
"""2020 与 2021 的总成绩按原公式重算。

offlinegrade = computegrade(周考均次, 期末排名, 期末应试人数)
grade = MOOCgrade * 0.4 + offlinegrade
2020 的周考均次是第 2、3、4 次周考排名的平均，不含第 1 次。
2021 的周考均次是第 1、2、3 次周考排名的平均。
缺排名或缺少 MOOCgrade 时总成绩为空，不填 0。
期末排名只用于计算结局，不作为预警特征。
"""
import os
import sys

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from experiment.settings import PRIVATE_FAIL_BELOW
OUT = os.path.join(ROOT, "processed", "private")
WEEKLY = {
    2020: ["第2次周考", "第3次周考", "第4次周考"],
    2021: ["第1次周考", "第2次周考", "第3次周考"],
}
FINAL = "期末考试"


def computegrade(rank1, rank2, whole):
    """与 data_2025/without_note/Func_offline_gradeinfo.py 相同。"""
    def part(rank, full):
        cuts = (0.05, 0.1, 0.15, 0.3, 0.5, 0.65, 0.8, 0.85, 0.90, 0.95)
        weights = (1, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7, 0.65, 0.6, 0.4, 0.3)
        limit = float(whole)
        for cut, weight in zip(cuts, weights):
            if rank <= limit * cut:
                return full * weight
        return full * weights[-1]

    return part(rank1, 40) + part(rank2, 20)


def rank_table(df, sheets):
    pieces = []
    for sheet in sheets:
        sub = df.loc[df["sheet"] == sheet, ["SID", "class_file", "学生排名"]].copy()
        sub["学生排名"] = pd.to_numeric(sub["学生排名"], errors="coerce")
        sub = sub.rename(columns={"学生排名": sheet})
        pieces.append(sub.drop_duplicates(["SID", "class_file"]))
    out = pieces[0]
    for piece in pieces[1:]:
        out = out.merge(piece, on=["SID", "class_file"], how="outer")
    return out


def one_year(year):
    path = os.path.join(OUT, "offline_%d.parquet" % year)
    df = pd.read_parquet(path)
    ranks = rank_table(df, WEEKLY[year])
    final = df.loc[df["sheet"] == FINAL, ["SID", "class_file", "学生排名", "考试应试人数"]].copy()
    final["期末排名"] = pd.to_numeric(final["学生排名"], errors="coerce")
    final["考试应试人数"] = pd.to_numeric(final["考试应试人数"], errors="coerce")
    final = final.drop_duplicates(["SID", "class_file"])
    merged = ranks.merge(final[["SID", "class_file", "期末排名", "考试应试人数"]], on=["SID", "class_file"], how="left")
    weekly = merged[WEEKLY[year]].mean(axis=1, skipna=False)
    offline = []
    for mean_rank, final_rank, whole in zip(weekly, merged["期末排名"], merged["考试应试人数"]):
        if pd.isna(mean_rank) or pd.isna(final_rank) or pd.isna(whole):
            offline.append(pd.NA)
        else:
            offline.append(computegrade(mean_rank, final_rank, whole))
    merged["year"] = str(year)
    merged["周考均次"] = weekly
    merged["offlinegrade"] = offline
    mooc = pd.read_parquet(os.path.join(OUT, "mooc_%d.parquet" % year), columns=["SID", "MOOCgrade"])
    mooc = mooc.drop_duplicates("SID")
    mooc["MOOCgrade"] = pd.to_numeric(mooc["MOOCgrade"], errors="coerce")
    out = merged.merge(mooc, on="SID", how="left")
    out["grade"] = out["MOOCgrade"] * 0.4 + pd.to_numeric(out["offlinegrade"], errors="coerce")
    known = out["grade"].notna()
    out["below_60"] = pd.Series(pd.NA, index=out.index, dtype="Int64")
    out.loc[known, "below_60"] = (out.loc[known, "grade"] < PRIVATE_FAIL_BELOW).astype(int)
    keep = ["year", "class_file", "SID", "周考均次", "期末排名", "考试应试人数", "MOOCgrade", "offlinegrade", "grade", "below_60"]
    print(year, "rows", len(out), "grade_missing", int(out["grade"].isna().sum()), flush=True)
    return out[keep]


def main():
    frames = [one_year(year) for year in (2020, 2021)]
    all_df = pd.concat(frames, ignore_index=True)
    all_df.to_parquet(os.path.join(OUT, "grade_2020_2021.parquet"), index=False)
    tags = [
        ("grade", "结局", "MOOCgrade×0.4 + offlinegrade，缺任意一项则为空"),
        ("below_60", "结局", "grade 低于 60 为 1。grade 为空时这一列也空，不算通过"),
        ("offlinegrade", "结局", "由周考均次和期末排名按原公式算出，含期末信息"),
        ("期末排名", "期末才有", "只用于计算结局，不作为预警特征"),
        ("周考均次", "无", "2020 为第2至4次周考排名均值；2021 为第1至3次。缺一次则整项为空"),
        ("MOOCgrade", "泄露", "参与总成绩公式，不作为预警特征"),
        ("考试应试人数", "无", "该班期末应试人数，计算排名分母"),
    ]
    pd.DataFrame(tags, columns=["field", "tag", "reason"]).to_csv(
        os.path.join(OUT, "grade_2020_2021_tags.csv"), index=False)
    if (all_df["grade"].dropna() < 0).any() or (all_df["grade"].dropna() > 100).any():
        raise SystemExit("总成绩超出 0 到 100")
    print("grade rows", len(all_df), flush=True)


if __name__ == "__main__":
    main()
