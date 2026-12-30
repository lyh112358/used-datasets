# -*- coding: utf-8 -*-
"""OULAD：保留四类结局和全部原始字段，只加标记，不切训练测试。"""
import os
import shutil

import pandas as pd

SRC = r"D:\Develop\Workshop\10_datasets\00_raw\oulad"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "processed", "oulad")
TAGS = [
    ("courses.csv", "code_module", "无", "课程编号"),
    ("courses.csv", "code_presentation", "无", "学期，B为二月，J为十月"),
    ("courses.csv", "module_presentation_length", "无", "课长，天"),
    ("studentInfo.csv", "gender", "无", "注册时已知"),
    ("studentInfo.csv", "region", "无", "注册时已知"),
    ("studentInfo.csv", "highest_education", "无", "注册时已知"),
    ("studentInfo.csv", "imd_band", "无", "注册时已知"),
    ("studentInfo.csv", "age_band", "无", "注册时已知"),
    ("studentInfo.csv", "num_of_prev_attempts", "无", "注册时已知"),
    ("studentInfo.csv", "studied_credits", "无", "注册时已知"),
    ("studentInfo.csv", "disability", "无", "注册时已知"),
    ("studentInfo.csv", "final_result", "结局", "Pass、Distinction、Fail、Withdrawn 四个都保留"),
    ("studentRegistration.csv", "date_registration", "无", "相对开学日的注册日"),
    ("studentRegistration.csv", "date_unregistration", "泄露",
     "官方说明：退课者此字段有日期且结局为 Withdrawn，读完者为空"),
    ("vle.csv", "activity_type", "无", "材料类型，课程安排"),
    ("vle.csv", "week_from", "无", "计划使用周"),
    ("vle.csv", "week_to", "无", "计划使用周"),
    ("studentVle.csv", "date", "无", "相对开学日的点击日，这一步不截断"),
    ("studentVle.csv", "sum_click", "无", "当日该材料点击次数"),
    ("assessments.csv", "assessment_type", "无", "CMA、TMA 或 Exam，课表"),
    ("assessments.csv", "date", "无", "截止日，相对开学日"),
    ("assessments.csv", "weight", "无", "权重是课表，不是学生分数"),
    ("studentAssessment.csv", "date_submitted", "无", "CMA/TMA 的提交日；Exam 的提交日另标"),
    ("studentAssessment.csv", "is_banked", "无", "是否沿用以往学期成绩"),
    ("studentAssessment.csv", "score", "无", "CMA/TMA 过程分保留；Exam 分数另标"),
    ("student_assessment_marked.csv", "score_exam", "期末才有", "assessment_type 为 Exam 的分数和提交日"),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    for name in ["courses.csv", "studentInfo.csv", "studentRegistration.csv",
                 "assessments.csv", "vle.csv", "studentVle.csv", "studentAssessment.csv"]:
        src = os.path.join(SRC, name)
        dst = os.path.join(OUT, name)
        if not os.path.exists(dst) or os.path.getsize(dst) != os.path.getsize(src):
            shutil.copy2(src, dst)
        print("copied", name, os.path.getsize(dst), flush=True)

    info = pd.read_csv(os.path.join(OUT, "studentInfo.csv"))
    reg = pd.read_csv(os.path.join(OUT, "studentRegistration.csv"))
    ass = pd.read_csv(os.path.join(OUT, "assessments.csv"))
    stu = pd.read_csv(os.path.join(OUT, "studentAssessment.csv"))
    marked = stu.merge(
        ass[["id_assessment", "code_module", "code_presentation",
             "assessment_type", "date", "weight"]],
        on="id_assessment", how="left")
    marked["tag"] = "无"
    exam = marked["assessment_type"].eq("Exam")
    marked.loc[exam, "tag"] = "期末才有"
    marked.to_csv(os.path.join(OUT, "student_assessment_marked.csv"), index=False)

    labels = info["final_result"].value_counts().to_dict()
    lines = [
        "studentInfo %d unique_student %d" % (len(info), info["id_student"].nunique()),
        "labels " + str(labels),
        "registration %d" % len(reg),
        "assessment_rows %d exam_rows %d unmatched_type %d"
        % (len(marked), int(exam.sum()), int(marked["assessment_type"].isna().sum())),
        "presentations " + str(sorted(info["code_presentation"].unique())),
    ]
    if set(labels) != {"Pass", "Distinction", "Fail", "Withdrawn"}:
        lines.append("FAIL labels")
    if labels.get("Withdrawn") != 10156 or labels.get("Fail") != 7052:
        lines.append("FAIL label counts")
    if int(marked["assessment_type"].isna().sum()) != 0:
        lines.append("FAIL assessment join")
    lines.append("OVERALL " + ("PASS" if not any(x.startswith("FAIL") for x in lines) else "FAIL"))
    text = "\n".join(lines) + "\n"
    open(os.path.join(OUT, "gates.txt"), "w", encoding="utf-8").write(text)
    pd.DataFrame(TAGS, columns=["table", "field", "tag", "reason"]).to_csv(
        os.path.join(OUT, "feature_tags.csv"), index=False)
    print(text, end="")


if __name__ == "__main__":
    main()
