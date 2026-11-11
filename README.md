# Used datasets

Public download of the tables that were actually read by the released papers in this account. Each study keeps its own folder. An institutional table is stored once for each distinct version. The same file is not copied into every study that read it.

## Scope

This release covers only the studies whose manuscripts are public:

| Study | Folder | Paper |
|---|---|---|
| Kinematics-inspired early warning | `ml-early-warning/private`, `ml-early-warning/private-raw`, `ml-early-warning/oulad` | *Kinematics-Inspired Behavioral Dynamics and Risk-Constrained Ensemble Learning for Student Performance Prediction in Blended Environments* (KSEM 2026) |
| Frozen warning-ratio protocol | `ml-early-warning/private`, `ml-early-warning/oulad` | *A Frozen Warning-Ratio Protocol for Cross-Semester Academic Risk Prediction* |

Tables for manuscripts still in preparation are **not** included. They will be released together with their papers.

## De-identification

Institutional row keys are one-way hashes. These files do not contain names, student numbers, class, or college. OULAD keys are the public student keys from Kuzilek, Hlosta, and Zdrahal, *Scientific Data* 2017 (CC BY 4.0). Where offerings are pooled, the offering code follows `::`.

Missing scores are left missing. They are not filled with zero.

## Where each released study reads

| Study | Folder | Version |
|---|---|---|
| Kinematics-inspired early warning | `ml-early-warning/private` | Institutional effect tables, T=2–5, 2020–2025. Training years 2020–2023 have had columns with no finite value removed. Widths are 116, 232, 389, 581. |
| Same study | `ml-early-warning/private-raw` | Raw-column version used beside the effect tables. |
| Same study | `ml-early-warning/oulad` | Pooled OULAD, presentations 2013B, 2013J, 2014B, 2014J. Widths are 115, 231, 376, 548. |
| Frozen warning-ratio protocol | `ml-early-warning/private`, `ml-early-warning/oulad` | Same effect tables; its dedicated T=2–5 release is at `frozen-warning-ratio-data`. |

## Splits used with these tables

Institutional effect and raw tables: train 2020–2023 (3,633 students, 140 fails), freeze the warning ratio on 2024 (871 students, 85 fails), test once on 2025 (910 students, 93 fails).

OULAD modeling tables: train `2013B` (3,336 rows, 1,241 fails) and `2013J` (6,153 rows, 1,956 fails), freeze on `2014B` (4,153 rows, 1,458 fails), test once on `2014J` (5,714 rows, 1,525 fails). The offerings inside those presentations are BBB, DDD, and FFF, plus EEE and GGG where that presentation has them.

## Split files

If a source file exceeds the per-file limit, it is split into `.part00`, `.part01`, ... parts. Concatenate them in name order to recover the original. On Windows:

```
cmd /c copy /b studentVle.csv.part00+studentVle.csv.part01+studentVle.csv.part02+studentVle.csv.part03+studentVle.csv.part04+studentVle.csv.part05 studentVle.csv
```

## Not in this release

- PhysioNet 2019. The source terms do not allow redistribution.
- Grade-file columns that name a person, a class, or a college.
- Offline score files that were not read.
- Raw platform logs.
- Tables for unpublished manuscripts: cross-table decision transfer, TabPFN source admission, landing search, and knowledge tracing.
- A second or third copy of the institutional effect tables.

## Related releases

- `frozen-warning-ratio-data` — dedicated T=2–5 modeling tables for the frozen warning-ratio study.
- `ksem2026-kinematic-risk-ensemble` — public implementation of the KSEM 2026 paper.
- `frozen-warning-ratio-protocol` — public manuscript of the frozen warning-ratio study.