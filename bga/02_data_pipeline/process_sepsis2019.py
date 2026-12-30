# -*- coding: utf-8 -*-
"""PhysioNet 2019 训练集：按原文件逐小时保留。不填 0，不另分训练测试。

SepsisLabel 是官方结局：脓毒症病人在临床起点前 6 小时起记为 1。
它不是床旁测量。空着的格子保持为空。
"""
import os

import pyarrow as pa
import pyarrow.parquet as pq

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "sepsis2019")
OUT = os.path.join(ROOT, "processed", "sepsis2019")
HEADER = (
    "HR|O2Sat|Temp|SBP|MAP|DBP|Resp|EtCO2|BaseExcess|HCO3|FiO2|pH|PaCO2|SaO2|"
    "AST|BUN|Alkalinephos|Calcium|Chloride|Creatinine|Bilirubin_direct|Glucose|"
    "Lactate|Magnesium|Phosphate|Potassium|Bilirubin_total|TroponinI|Hct|Hgb|"
    "PTT|WBC|Fibrinogen|Platelets|Age|Gender|Unit1|Unit2|HospAdmTime|ICULOS|"
    "SepsisLabel"
)
MEASURES = HEADER.split("|")[:-1]
AGE_I = MEASURES.index("Age")
GENDER_I = MEASURES.index("Gender")
ICULOS_I = MEASURES.index("ICULOS")
OFFICIAL = {
    "training_setA": (20336, 1790, 790215),
    "training_setB": (20000, 1142, 761995),
}


def to_float(token):
    if token == "NaN":
        return None
    return float(token)


def read_one(path):
    with open(path, encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    if not lines or lines[0] != HEADER:
        return "bad_header", None
    rows = []
    sepsis = False
    prev = "0"
    revert = 0
    empty = 0
    ages = set()
    genders = set()
    icu_gap = 0
    prev_icu = None
    for line in lines[1:]:
        if line == "":
            continue
        parts = line.split("|")
        if len(parts) != 41:
            return "bad_width", None
        if any(part == "" for part in parts):
            empty += 1
        label = parts[-1]
        if label not in ("0", "1"):
            return "bad_label", None
        if prev == "1" and label == "0":
            revert += 1
        prev = label
        if label == "1":
            sepsis = True
        values = [to_float(part) for part in parts[:-1]]
        if values[AGE_I] is not None:
            ages.add(values[AGE_I])
        if values[GENDER_I] is not None:
            genders.add(values[GENDER_I])
        icu = values[ICULOS_I]
        if icu is None or int(icu) != icu:
            return "bad_iculos", None
        icu = int(icu)
        if prev_icu is not None and icu != prev_icu + 1:
            icu_gap += 1
        prev_icu = icu
        rows.append((values, int(label)))
    if not rows:
        return "empty", None
    info = {
        "sepsis": sepsis,
        "hours": len(rows),
        "revert": revert,
        "empty": empty,
        "age_change": int(len(ages) > 1),
        "gender_change": int(len(genders) > 1),
        "icu_gap": icu_gap,
        "rows": rows,
    }
    return "ok", info


def schema():
    fields = [pa.field("set", pa.string()), pa.field("patient_id", pa.string())]
    fields.extend(pa.field(name, pa.float64()) for name in MEASURES)
    fields.append(pa.field("SepsisLabel", pa.int8()))
    return pa.schema(fields)


def flush(writer, batch, path):
    if not batch:
        return writer
    columns = {"set": [], "patient_id": [], "SepsisLabel": []}
    for name in MEASURES:
        columns[name] = []
    for set_name, patient_id, values, label in batch:
        columns["set"].append(set_name)
        columns["patient_id"].append(patient_id)
        columns["SepsisLabel"].append(label)
        for name, value in zip(MEASURES, values):
            columns[name].append(value)
    table = pa.table(columns, schema=schema())
    if writer is None:
        writer = pq.ParquetWriter(path, table.schema)
    writer.write_table(table)
    batch.clear()
    return writer


def main():
    os.makedirs(OUT, exist_ok=True)
    out_path = os.path.join(OUT, "hourly.parquet")
    if os.path.exists(out_path):
        os.remove(out_path)
    writer = None
    batch = []
    totals = {key: 0 for key in (
        "patients", "sepsis", "hours", "revert", "empty", "age_change", "gender_change", "icu_gap", "bad")}
    per_set = {}
    try:
        for folder, set_name in (("training_setA", "A"), ("training_setB", "B")):
            directory = os.path.join(SRC, folder)
            names = sorted(name for name in os.listdir(directory) if name.endswith(".psv"))
            stat = {key: 0 for key in totals}
            ids = set()
            for index, name in enumerate(names, start=1):
                patient_id = name[:-4]
                if patient_id in ids or not patient_id.startswith("p") or len(patient_id) != 7:
                    raise SystemExit("重复或非法编号 %s %s" % (folder, name))
                ids.add(patient_id)
                status, info = read_one(os.path.join(directory, name))
                if status != "ok":
                    raise SystemExit("%s %s %s" % (folder, name, status))
                stat["patients"] += 1
                stat["sepsis"] += int(info["sepsis"])
                stat["hours"] += info["hours"]
                stat["revert"] += info["revert"]
                stat["empty"] += info["empty"]
                stat["age_change"] += info["age_change"]
                stat["gender_change"] += info["gender_change"]
                stat["icu_gap"] += info["icu_gap"]
                for values, label in info["rows"]:
                    batch.append((set_name, patient_id, values, label))
                if len(batch) >= 200000:
                    writer = flush(writer, batch, out_path)
                if index % 4000 == 0:
                    print(folder, index, "sepsis", stat["sepsis"], flush=True)
            expect_n, expect_sepsis, expect_hours = OFFICIAL[folder]
            if (len(names), stat["patients"], stat["sepsis"], stat["hours"]) != (
                    expect_n, expect_n, expect_sepsis, expect_hours):
                raise SystemExit("%s 计数 %s 与已核对的 %s 不一致" % (folder, stat, OFFICIAL[folder]))
            if stat["revert"] or stat["empty"]:
                raise SystemExit("%s 标签回退 %d 或空格子 %d，先停下来" % (folder, stat["revert"], stat["empty"]))
            per_set[set_name] = stat
            for key in totals:
                totals[key] += stat[key]
            print(folder, "done", stat["patients"], stat["sepsis"], stat["hours"], flush=True)
        writer = flush(writer, batch, out_path)
    except SystemExit:
        if writer is not None:
            writer.close()
            writer = None
        if os.path.exists(out_path):
            os.remove(out_path)
        raise
    finally:
        if writer is not None:
            writer.close()

    if totals["sepsis"] != 2932 or totals["patients"] != 40336:
        raise SystemExit("合计不对 %s" % totals)

    tags = [
        ("hourly.parquet", "SepsisLabel", "结局",
         "官方结局。脓毒症病人从临床起点前 6 小时起为 1，非脓毒症病人全为 0。不是床旁测量，不能当作特征。"),
        ("hourly.parquet", "HR O2Sat Temp SBP MAP DBP Resp EtCO2", "无", "逐小时体征。缺失保持为空，不填 0。"),
        ("hourly.parquet", "BaseExcess HCO3 FiO2 pH PaCO2 SaO2 AST BUN Alkalinephos Calcium Chloride Creatinine Bilirubin_direct Glucose Lactate Magnesium Phosphate Potassium Bilirubin_total TroponinI Hct Hgb PTT WBC Fibrinogen Platelets", "无", "逐小时化验。缺失保持为空，不填 0。"),
        ("hourly.parquet", "Age Gender Unit1 Unit2 HospAdmTime", "无", "入 ICU 时已能知道的描述，每个小时重复同一值。缺失保持为空。"),
        ("hourly.parquet", "ICULOS", "无", "当前这一小时距入 ICU 的小时数，是时间坐标，不是出院时才知道的总住院日。"),
        ("hourly.parquet", "set patient_id", "键", "官方训练集 A 或 B，以及文件名中的病人编号。"),
    ]
    with open(os.path.join(OUT, "feature_tags.csv"), "w", encoding="utf-8", newline="") as handle:
        handle.write("table,field,tag,reason\n")
        for row in tags:
            handle.write(",".join('"%s"' % part.replace('"', '""') for part in row) + "\n")

    # 回读确认没有把空值写成 0，且结局人数仍是 2932
    import pyarrow.compute as pc
    table = pq.read_table(out_path, columns=["set", "patient_id", "EtCO2", "SepsisLabel"])
    etco2_null = pc.sum(pc.is_null(table.column("EtCO2"))).as_py()
    label_null = pc.sum(pc.is_null(table.column("SepsisLabel"))).as_py()
    if label_null or etco2_null == 0:
        raise SystemExit("回读异常：结局空值 %s，EtCO2 空值 %s" % (label_null, etco2_null))
    lines = [
        "patients %d" % totals["patients"],
        "sepsis_patients %d" % totals["sepsis"],
        "hours %d" % totals["hours"],
        "setA patients %d sepsis %d hours %d icu_gap %d age_change %d gender_change %d" % (
            per_set["A"]["patients"], per_set["A"]["sepsis"], per_set["A"]["hours"],
            per_set["A"]["icu_gap"], per_set["A"]["age_change"], per_set["A"]["gender_change"]),
        "setB patients %d sepsis %d hours %d icu_gap %d age_change %d gender_change %d" % (
            per_set["B"]["patients"], per_set["B"]["sepsis"], per_set["B"]["hours"],
            per_set["B"]["icu_gap"], per_set["B"]["age_change"], per_set["B"]["gender_change"]),
        "label_revert 0",
        "empty_cells 0",
        "EtCO2_null %d" % etco2_null,
        "SepsisLabel_null 0",
        "official patients 40336 sepsis 2932",
        "OVERALL PASS",
    ]
    text = "\n".join(lines) + "\n"
    with open(os.path.join(OUT, "gates.txt"), "w", encoding="utf-8") as handle:
        handle.write(text)
    print(text, end="")


if __name__ == "__main__":
    main()
