# -*- coding: utf-8 -*-
"""PhysioNet 2012：48 小时测量原样保留。不切 24 小时，不另分训练测试。"""
import os
import zipfile

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHY = os.path.join(ROOT, "data", "physionet2012")
OUT = os.path.join(ROOT, "processed", "physionet2012")

ADMISSION = {"Age", "Gender", "Height", "ICUType"}
BODY = {"Weight"}
VITAL = {
    "DiasABP", "FiO2", "GCS", "HR", "MAP", "MechVent", "NIDiasABP", "NIMAP",
    "NISysABP", "RespRate", "SaO2", "SysABP", "Temp", "Urine",
}
LAB = {
    "Albumin", "ALP", "ALT", "AST", "Bilirubin", "BUN", "Cholesterol",
    "Creatinine", "Glucose", "HCO3", "HCT", "K", "Lactate", "Mg", "Na",
    "PaCO2", "PaO2", "pH", "Platelets", "TroponinI", "TroponinT", "WBC",
}


def kind_of(name):
    if name in ADMISSION:
        return "入院"
    if name in BODY:
        return "体重"
    if name in VITAL:
        return "体征"
    if name in LAB:
        return "化验"
    return "其他"


def rows_of(zf, set_name):
    for member in zf.namelist():
        if not member.lower().endswith(".txt"):
            continue
        text = zf.read(member).decode("utf-8")
        lines = text.splitlines()
        rid = None
        for line in lines[1:]:
            parts = line.split(",")
            if len(parts) < 3:
                continue
            t, param, val = parts[0], parts[1], parts[2]
            if param == "RecordID":
                rid = val
                continue
            yield (set_name, rid, t, param, val, kind_of(param), "无")


def main():
    os.makedirs(OUT, exist_ok=True)
    frames = []
    for set_name, zname in ("A", "set-a.zip"), ("B", "set-b.zip"):
        with zipfile.ZipFile(os.path.join(PHY, zname)) as zf:
            df = pd.DataFrame(
                rows_of(zf, set_name),
                columns=["set", "record_id", "time", "parameter", "value", "kind", "tag"])
        print(set_name, len(df), df["record_id"].nunique(), flush=True)
        frames.append(df)
    meas = pd.concat(frames, ignore_index=True)
    unknown = sorted(set(meas.loc[meas["kind"].eq("其他"), "parameter"]))
    meas.to_parquet(os.path.join(OUT, "measurements.parquet"), index=False)

    pieces = []
    for name, split in ("Outcomes-a.txt", "A"), ("Outcomes-b.txt", "B"):
        oc = pd.read_csv(os.path.join(PHY, name))
        oc.insert(0, "set", split)
        pieces.append(oc)
    outcomes = pd.concat(pieces, ignore_index=True)
    outcomes.to_csv(os.path.join(OUT, "outcomes.csv"), index=False)

    tags = pd.DataFrame([
        ("measurements.parquet", "parameter/value", "无", "48 小时内的入院、体重、体征、化验，这一步不截断"),
        ("outcomes.csv", "In-hospital_death", "结局", "是否院内死亡"),
        ("outcomes.csv", "Length_of_stay", "期末才有", "出院才知道的住院天数"),
        ("outcomes.csv", "Survival", "期末才有", "出院才知道的存活天数"),
        ("outcomes.csv", "SAPS-I", "无法预警", "结局文件里的汇总分，不是逐次测量"),
        ("outcomes.csv", "SOFA", "无法预警", "结局文件里的汇总分，不是逐次测量"),
    ], columns=["table", "field", "tag", "reason"])
    tags.to_csv(os.path.join(OUT, "feature_tags.csv"), index=False)

    death = int(outcomes["In-hospital_death"].sum())
    lines = [
        "measurements %d records %d" % (len(meas), meas["record_id"].nunique()),
        "sets " + str(meas["set"].value_counts().to_dict()),
        "unknown " + str(unknown),
        "outcomes %d death %d" % (len(outcomes), death),
    ]
    ok = (
        meas["record_id"].nunique() == 8000
        and len(outcomes) == 8000
        and death == 554 + 568
        and not unknown
        and meas["tag"].eq("无").all()
    )
    lines.append("OVERALL " + ("PASS" if ok else "FAIL"))
    text = "\n".join(lines) + "\n"
    open(os.path.join(OUT, "gates.txt"), "w", encoding="utf-8").write(text)
    print(text, end="")


if __name__ == "__main__":
    main()
