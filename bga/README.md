# BGA — data for the 12 pre-specified cohorts

Paper: *BGA: Certified Discrete Quota Optimization for Capacity-Constrained Fair Early Warning* (Yinghe Li, Juan Chen, Haiyang Jia; manuscript v5, 2026-11-25).

Code, result tables and the manuscript: [`bga-certified-quota-optimization`](https://github.com/lyh112358/bga-certified-quota-optimization).

This folder is the data half of the paper's public release. It covers **11 of the 12 natural cohorts** of Table 1 of the manuscript: OULAD *Fail* × 4 groupings, OULAD *Withdraw* × 4 groupings, PhysioNet/CinC 2012 × 3 groupings. The twelfth cohort (PhysioNet/CinC 2019, Sepsis × `unit1`) is not redistributed: the source terms do not allow it; the data can be obtained from PhysioNet directly.

## `01_data/` — processed source tables

| Folder | Files | Source |
|---|---|---|
| `oulad/` | `studentInfo.csv`, `studentAssessment.csv`, `assessments.csv`, `courses.csv`, `vle.csv`, `studentRegistration.csv`, `student_assessment_marked.csv`, `feature_tags.csv`, `gates.txt` | OULAD, <https://analyse.kmi.open.ac.uk/open-dataset> (CC BY 4.0). `student_assessment_marked.csv` is the assessment table after re-marking (see `process_oulad.py`). The 453 MB raw activity log `studentVle.csv` is **not** mirrored — take it from the official OULAD site and put it in this folder before re-running the pipeline. |
| `physionet2012/` | `measurements.parquet`, `outcomes.csv`, `feature_tags.csv`, `gates.txt` | PhysioNet/CinC Challenge 2012, <https://physionet.org/content/challenge-2012/> |

`feature_tags.csv` and `gates.txt` record which columns enter the model and how they are typed (numeric / categorical / score) for the model interface.

## `02_data_pipeline/` — the processing scripts

| File | Role |
|---|---|
| `process_oulad.py` | OULAD: builds the Fail and Withdraw matrices (mid-semester horizon) |
| `process_physionet2012.py` | PhysioNet 2012: 48 h ICU-mortality matrices, cohort and group fields (ICU type, age) |
| `process_sepsis2019.py` | Sepsis 2019: 24 h Sepsis-3 onset matrices, hospital-unit groups (the data of this cohort is not redistributed) |
| `process_rest.py`, `process_private.py`, `grade_2020_2021.py` | remaining source preparations (other datasets of the wider study; the institutional course parts are not redistributed) |

## `03_matrices/` — the model-ready matrices (what the experiments read)

- `cache/{dataset}_{fit,val}.npz` and `sealed/{dataset}_test.npz` — per split: `x` (features), `type_id`, `value`, `cat_id`, `observed` (typed representation), `n_categories`, `score_columns`; `sealed/labels/{dataset}_test.npz` holds the test labels `y`.
- `folds/{dataset}_fit.npy` — the cross-validation fold id of every fit row.
- `groups/{dataset}__{grouping}_{val,test}.npy` and `…__meta.json` — the group label of every validation / test row (the 12 cohorts) with their cached statistics.

Split sizes (rows / positives) — the test positives equal $M^{test}$ of the manuscript's Table 1:

| Dataset | fit | val | test | features |
|---|---:|---:|---:|---:|
| `oulad` | 9812 / 3242 | 5191 / 1833 | 7434 / 1977 | 11 |
| `oulad_withdraw` | 10649 / 837 | 5796 / 605 | 8077 / 643 | 11 |
| `physionet2012` | 2396 / 351 | 1604 / 203 | 4000 / 568 | 41 |

The 12 cohort files in `groups/`:

| Dataset | Grouping files |
|---|---|
| `oulad` | `code_module`, `education3`, `disability`, `age2` |
| `oulad_withdraw` | `code_module`, `education3`, `disability`, `age2` |
| `physionet2012` | `icu_merged`, `icu_raw`, `age4` |

## Not here

- The institutional course dataset (2020–2025, six-year university course validation and the Fall 2026 dispatch pilot): the raw sheets contain names, student numbers, class, college and gender; not redistributed. Its de-identified modelling table is published for the earlier KSEM 2026 paper in `ksem2026/`.
- PhysioNet/CinC 2019 (Sepsis): the source terms do not allow redistribution; the cohort is defined by `process_sepsis2019.py` and can be rebuilt from the source.
- The wider-study datasets not used in the 12 cohorts (`backblaze2023`, `uci697`, `cmapss`, `ncmapss`, `tabred`).