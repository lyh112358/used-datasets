# Frozen Warning Ratio — modeling data and data-processing code

Paper: *Frozen Warning Ratio: Quota Stability and Window Timing for Cross-Semester Academic Early Warning* (Yinghe Li, Juan Chen, Haiyang Jia; LNCS 12-page manuscript, 2026-11-25).

This folder is the data half of the paper's public release. The experiment code and the result tables are in [`frozen-warning-ratio-code`](https://github.com/lyh112358/frozen-warning-ratio-code); the manuscript is in the same repository ([`paper/FWR.pdf`](https://github.com/lyh112358/frozen-warning-ratio-code/blob/main/paper/FWR.pdf)).

Two tables per (horizon `T`, cohort) cell: `T` = number of equal-length time stages the semester is cut into (`T = 2 … 5`), the features are the cumulative stage features up to stage `T / T` (all stages). Every file carries `SID` (row key), the feature columns and `grade_label` (1 = failed the course).

## `private/` — institutional blended course (2020–2025)

24 files: `T{2,3,4,5}_{2020,…,2025}.csv`.

| Cohort | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |
|---|---:|---:|---:|---:|---:|---:|
| Rows | 919 | 914 | 913 | 887 | 871 | 910 |

| Horizon T | Feature columns | Columns incl. `SID`, `grade_label` |
|---:|---:|---:|
| 2 | 116 | 118 |
| 3 | 232 | 234 |
| 4 | 389 | 391 |
| 5 | 581 | 583 |

Features: cumulative behavioural features `LE_*`, `LS_*`, `LAcc_*`, `RPI_*`, completion ratios `完成率_*` over `video` / `chapter` / `homework` / `all`; score columns `SC_{chapter,homework,exam}_{n,mean,max,last}`; and `BCS_*` columns (between-cohort standardised copies of the behavioural and score features). Missing values stay missing.

`SID` is a one-way hash; the tables contain no names, student numbers, class, college or gender.

## `oulad/` — OULAD (2013B, 2013J, 2014B, 2014J)

16 files: `T{2,3,4,5}_{2013B,2013J,2014B,2014J}.csv`. Modules (offerings) of one presentation are pooled into one table; `SID` is `{hash}::{module}_{presentation}` (e.g. `23629::BBB_2013B`). `grade_label` = 1 for Fail, 0 for Pass/Distinction (withdrawn students are not in the table).

| Presentation | 2013B | 2013J | 2014B | 2014J |
|---|---:|---:|---:|---:|
| Rows | 3336 | 6153 | 4153 | 5714 |

| Horizon T | Feature columns | Columns incl. `SID`, `grade_label` |
|---:|---:|---:|
| 2 | 115 | 117 |
| 3 | 231 | 233 |
| 4 | 376 | 378 |
| 5 | 548 | 550 |

Features: OULAD behavioural aggregates over `content` / `quiz_vle` / `forum` (`LE_*`, `LS_*`, `LAcc_*`, `RPI_*`), assessment scores (CMA/TMA: `SC_*`) and counts.

## `02_data_pipeline/` — the code that builds the tables

| File | Role |
|---|---|
| `pipeline_extract.py` | raw platform exports → `rebuilt_data/master/master_{year}.csv` (per-student raw feature table) |
| `stage_partition_time_based.py` | equal-length stage partition of the semester → `stage_mapping_timebased/` (stage boundaries, task → stage map) |
| `pipeline_stages_timebased.py` | cumulative stage features per K and window |
| `pipeline_private_effect_v1.py` | institutional course: effect table `private_effect_v1/unified/K6/K6_T{T}_{year}.csv` |
| `pipeline_oulad_effect_v1.py` | OULAD: effect table `oulad_effect_v1/unified/K6/K6_T{T}_{module}_{term}.csv` |
| `config_rebuild.py`, `feature_engineering.py` | shared paths / feature helpers |
| `stage_mapping_timebased/` | the stage partition data (boundaries, exam dates, task → stage maps) for 2020–2025 |
| `make_release_tables.py` | the last step: turns the effect tables into exactly the files in `private/` and `oulad/` |

What the release step does (verified: feature counts reproduce the tables above; values agree to floating-point round-off, ≤ 1e-14):

- **private** — drops score columns (`SC_*_{mean,max,last}`, `BCS_SC_*`) that have no finite value on the training years 2020–2023 (in practice the exam-score columns). All other values, including missing ones, are kept.
- **oulad** — pools the module files of a presentation, renames `label_F` to `grade_label`, prefixes `SID` with `::{module}_{term}`, and drops the columns that are constant on the pooled training years 2013B + 2013J (plus the empty exam-score columns).

Run:

```
python 02_data_pipeline/make_release_tables.py --src <private_rebuild folder> --out .
```

The scripts contain absolute paths of the original working tree (`D:\Develop\Workshop\...`) and must be edited to your checkout.

## Not here

- Raw institutional exports (they contain personal / quasi-identifying fields) and the raw OULAD files (public: <https://analyse.kmi.open.ac.uk/open-dataset>).
- The experiment code, the search scripts and the result tables: see [`frozen-warning-ratio-code`](https://github.com/lyh112358/frozen-warning-ratio-code).