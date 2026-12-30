# KSEM 2026 — modeling data and data-processing code

Paper: *Kinematics-Inspired Behavioral Dynamics and Risk-Constrained Ensemble Learning for Student Performance Prediction in Blended Environments* (KSEM 2026, LNAI 16631, pp. 381–391, DOI 10.1007/978-981-92-2759-4_28).

This folder is the data half of the paper's public release. The experiment code and the result tables are in [`ksem2026-kinematic-risk-ensemble`](https://github.com/lyh112358/ksem2026-kinematic-risk-ensemble).

## `01_data/` — the six cohort tables the paper's experiments read

`Merged_2020_全特征_updated.csv` … `Merged_2025_全特征_updated.csv`: one file per cohort of the institutional "Fundamentals of Programming" course. Role, row count, label count, rate and imbalance ratio of every cohort equal Table 1 of the paper:

| File | Role in paper | Total | Failed | Passed | Rate (%) | IR (Neg:Pos) | Columns |
|---|---|---:|---:|---:|---:|---:|---:|
| `Merged_2020_全特征_updated.csv` | Source (train) | 919 | 20 | 899 | 2.18 | 45.0:1 | 375 |
| `Merged_2021_全特征_updated.csv` | Source (train) | 882 | 26 | 856 | 2.95 | 32.9:1 | 375 |
| `Merged_2022_全特征_updated.csv` | Source (train) | 913 | 23 | 890 | 2.52 | 38.7:1 | 373 |
| `Merged_2023_全特征_updated.csv` | Source (train) | 859 | 24 | 835 | 2.79 | 34.8:1 | 373 |
| `Merged_2024_全特征_updated.csv` | Source (train) | 871 | 78 | 793 | 8.96 | 10.2:1 | 373 |
| `Merged_2025_全特征_updated.csv` | Target (test) | 880 | 85 | 795 | 9.66 | 9.4:1 | 373 |

Columns, in order:

- `SID` — row key, a one-way hash (32 hex characters in 2020–2021, 64 in 2022–2025).
- Platform and grade columns taken from the course exports: `MOOCgrade`, `作业总成绩`, discussion counts (`总讨论数`, `发表讨论`, `回复讨论`, `获赞数`), task completion times (`任务点完成时间.*`), chapter-quiz and assignment times and scores (`章节测验完成时间.*`, `作业完成时间.*`, `章节测验成绩.*`, `作业成绩.*`), etc.
- Cumulative stage features: `LE_*`, `LS_*`, `LAcc_*`, `RPI_*` and completion ratios `完成*%.*` over `video` / `chapter` / `homework` / `all`, for the cumulative stages `Jieduan1` … `Jieduan12345` … `Jieduan5`.
- `grade` (final course score) and `grade_label` (1 = at risk / failed, the label the paper evaluates on).

2020–2021 have 375 columns; 2022–2025 have 373: they drop `LAcc_video__Jieduan4`, `LAcc_chapter__Jieduan4`, `LAcc_all__Jieduan4` and add `LS_homework__Jieduan5`.

The tables contain no names, student numbers, class or college.

## `02_data_pipeline/` — core data-processing code

The code that turns the platform exports into the tables above:

| File | Role |
|---|---|
| `hash.py` | one-way hashing of student identifiers |
| `data_desensitization.py` | de-identification pass over raw LMS exports |
| `Normal_data_conducted_real.py` | reads one cohort's raw exports and assembles the per-student feature rows |
| `Calculate_method.py` | `LE` / `LS` / `LAcc` / `RPI` and completion-ratio computations |
| `Func_offline_gradeinfo.py` | offline (classroom / exam) score contribution |
| `Data_handler.py` | loops over the six cohort folders and writes the per-cohort results |

The raw exports are not redistributed here (see below). `Data_handler.py` expects them in `data2020/ … data2025/` beside the script; `data_desensitization.py` expects them under `01_data/raw_exports/`.

## Checksums

`MANIFEST.sha256` lists SHA-256 for every file in this folder. From the repository root:

```
sha256sum -c ksem2026/MANIFEST.sha256
```

## Not here

- Raw institutional exports: they contain personal and quasi-identifying fields (for example class, college and gender in the grade files) and are not redistributed.
- The experiment code, hyperparameter files and result tables: see [`ksem2026-kinematic-risk-ensemble`](https://github.com/lyh112358/ksem2026-kinematic-risk-ensemble).