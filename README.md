# Used datasets

Public download of the tables that were actually read by the released papers in this account. Each study keeps its own folder. An institutional table is stored once for each distinct version. The same file is not copied into every study that read it.

## Scope

| Study | Folder | Paper |
|---|---|---|
| Kinematics-inspired early warning (KSEM 2026) | `ksem2026/` | *Kinematics-Inspired Behavioral Dynamics and Risk-Constrained Ensemble Learning for Student Performance Prediction in Blended Environments* (KSEM 2026, LNAI 16631, pp. 381–391) |
| Frozen warning ratio (manuscript 2026-11-25) | `frozen-warning-ratio/` | *Frozen Warning Ratio: Quota Stability and Window Timing for Cross-Semester Academic Early Warning* |
| BGA — certified quota optimization (manuscript 2026-11-25) | `bga/` | *BGA: Certified Discrete Quota Optimization for Capacity-Constrained Fair Early Warning* |

Only data read by a published paper or a finalized manuscript is included; work not reflected in a paper is not.

## `ksem2026/` — read by the KSEM 2026 paper

Institutional "Fundamentals of Programming" course, six cohorts 2020–2025, one CSV per cohort in `ksem2026/01_data/`. Role, rows, labels, rate and imbalance ratio equal Table 1 of the paper:

| File | Role in paper | Total | Failed | Passed | Rate (%) | IR (Neg:Pos) | Columns |
|---|---|---:|---:|---:|---:|---:|---:|
| `Merged_2020_全特征_updated.csv` | Source (train) | 919 | 20 | 899 | 2.18 | 45.0:1 | 375 |
| `Merged_2021_全特征_updated.csv` | Source (train) | 882 | 26 | 856 | 2.95 | 32.9:1 | 375 |
| `Merged_2022_全特征_updated.csv` | Source (train) | 913 | 23 | 890 | 2.52 | 38.7:1 | 373 |
| `Merged_2023_全特征_updated.csv` | Source (train) | 859 | 24 | 835 | 2.79 | 34.8:1 | 373 |
| `Merged_2024_全特征_updated.csv` | Source (train) | 871 | 78 | 793 | 8.96 | 10.2:1 | 373 |
| `Merged_2025_全特征_updated.csv` | Target (test) | 880 | 85 | 795 | 9.66 | 9.4:1 | 373 |

`ksem2026/02_data_pipeline/` is the data-processing code (identifier hashing, de-identification, `LE`/`LS`/`LAcc`/`RPI` feature computation, cohort assembly). Column list: `ksem2026/README.md`. Checksums: `ksem2026/MANIFEST.sha256`.

The code and result tables of this paper are in `ksem2026-kinematic-risk-ensemble`.

## `frozen-warning-ratio/` — read by the protocol study

- `frozen-warning-ratio/private` — institutional effect tables, T=2–5, 2020–2025 (24 files). Training years 2020–2023 have had columns with no finite value removed. Widths are 116, 232, 389, 581.
- `frozen-warning-ratio/oulad` — pooled OULAD, presentations 2013B, 2013J, 2014B, 2014J (16 files). Widths are 115, 231, 376, 548.

`frozen-warning-ratio/02_data_pipeline/` holds the data-processing code (stage partition, stage features, effect tables, and `make_release_tables.py`, which rebuilds these 40 files from the effect tables) and `frozen-warning-ratio/README.md` documents the columns. The experiment code is in `frozen-warning-ratio-code`; the manuscript is in `frozen-warning-ratio-protocol`.

## `bga/` — read by the BGA manuscript

- `bga/01_data/` — processed source tables for OULAD (`oulad/`, without the 453 MB raw `studentVle.csv`) and PhysioNet/CinC 2012 (`physionet2012/`)
- `bga/02_data_pipeline/` — the processing scripts (`process_oulad.py`, `process_physionet2012.py`, ...)
- `bga/03_matrices/` — the model-ready matrices the experiments read: `cache/` (fit, val), `sealed/` (test, labels), `folds/`, and `groups/` (the cohort labels of the 11 released cohorts: OULAD Fail × 4, OULAD Withdraw × 4, PhysioNet 2012 × 3)

The split sizes and test-positive counts equal Table 1 of the manuscript. The PhysioNet/CinC 2019 (Sepsis) cohort is not redistributed. Details: `bga/README.md`.
## Splits used with the protocol study tables

Institutional effect tables: train 2020–2023 (3,633 students, 140 fails), freeze the warning ratio on 2024 (871 students, 85 fails), test once on 2025 (910 students, 93 fails).

OULAD modeling tables: train `2013B` (3,336 rows, 1,241 fails) and `2013J` (6,153 rows, 1,956 fails), freeze on `2014B` (4,153 rows, 1,458 fails), test once on `2014J` (5,714 rows, 1,525 fails). The offerings inside those presentations are BBB, DDD, and FFF, plus EEE and GGG where that presentation has them.

## De-identification

Institutional row keys are one-way hashes (32 hex characters; 64 in the 2022–2025 KSEM tables). These files do not contain names, student numbers, class, or college. OULAD keys are the public student keys from Kuzilek, Hlosta, and Zdrahal, *Scientific Data* 2017 (CC BY 4.0). Where offerings are pooled, the offering code follows `::`.

Missing scores are left missing. They are not filled with zero.

## Split files

If a source file exceeds the per-file limit, it is split into `.part00`, `.part01`, ... parts. Concatenate them in name order to recover the original. On Windows:

```
cmd /c copy /b studentVle.csv.part00+studentVle.csv.part01+studentVle.csv.part02+studentVle.csv.part03+studentVle.csv.part04+studentVle.csv.part05 studentVle.csv
```

## Not in this release

- PhysioNet 2019. The source terms do not allow redistribution.
- Raw institutional exports (platform logs and grade files). They carry personal and quasi-identifying fields; the de-identified modeling tables and the code that builds them are here instead.
- OULAD raw files. The dataset is public at its original source (Kuzilek, Hlosta, and Zdrahal, *Scientific Data* 2017, CC BY 4.0) and is not mirrored here.
- Grade-file columns that name a person, a class, or a college.
- Offline score files that were not read.
- Raw platform logs.
- Tables for unpublished manuscripts: cross-table decision transfer, TabPFN source admission, landing search, and knowledge tracing.
- The raw-column variant of the institutional tables (`private-raw`): it is not read by a paper.
- A second or third copy of the institutional effect tables.

## Related releases

- `ksem2026-kinematic-risk-ensemble` — public implementation and result tables of the KSEM 2026 paper.
- `frozen-warning-ratio-data` — dedicated T=2–5 modeling tables for the frozen warning-ratio study.
- `frozen-warning-ratio-protocol` — public manuscript of the frozen warning-ratio study.
- `frozen-warning-ratio-code` — experiment code and result tables of the frozen warning-ratio study.
- `bga-certified-quota-optimization` — code, result tables and manuscript of the BGA paper.