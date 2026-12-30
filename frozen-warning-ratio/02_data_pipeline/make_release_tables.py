# -*- coding: utf-8 -*-
"""Rebuild the released frozen-warning-ratio tables from the effect tables.

Inputs (produced by pipeline_private_effect_v1.py / pipeline_oulad_effect_v1.py):

    <src>/private_effect_v1/unified/K6/K6_T{T}_{year}.csv       T in 2..5, year in 2020..2025
    <src>/oulad_effect_v1/unified/K6/K6_T{T}_{module}_{term}.csv  T in 2..5

Outputs (the files of this folder):

    private/T{T}_{year}.csv     T in 2..5, year in 2020..2025
    oulad/T{T}_{term}.csv       T in 2..5, term in 2013B, 2013J, 2014B, 2014J

What the release does (nothing else is changed):

  private
    Drops the score columns (`SC_*_{mean,max,last}` and `BCS_SC_*`) that have no
    finite value on the training years 2020-2023 (in practice the exam-score
    columns).  All other values, including missing ones, are kept as they are.

  oulad
    Pools the module files of one presentation into one table and prefixes the
    row key: SID -> "{SID}::{module}_{term}".  The label column `label_F` is
    renamed `grade_label`.  Columns whose value is constant on the pooled
    training years (2013B + 2013J, `nunique <= 1`) are dropped, as are the empty
    exam-score columns.  Column order: SID, training-year feature union,
    grade_label.

The same logic is what the experiment code's loaders implement
(`load_private_effect.load_effect_frames` / `load_oulad_effect.load_oulad_frames`).

Usage:
    python make_release_tables.py [--src <dir>] [--out <dir>]
    --src  folder that contains private_effect_v1/ and oulad_effect_v1/
           (default: the private_rebuild folder of the working tree)
    --out  output folder (default: parent folder of this script)
"""
from __future__ import annotations

import argparse
import os

import numpy as np
import pandas as pd

TS = (2, 3, 4, 5)
PRIVATE_YEARS = (2020, 2021, 2022, 2023, 2024, 2025)
PRIVATE_TRAIN = (2020, 2021, 2022, 2023)
STATS = ("mean", "max", "last")

OULAD_TERM = {2013: "2013B", 2014: "2013J", 2015: "2014B", 2016: "2014J"}
OULAD_TRAIN = (2013, 2014)
OULAD_MPS = {
    2013: ("BBB_2013B", "DDD_2013B", "FFF_2013B"),
    2014: ("BBB_2013J", "DDD_2013J", "EEE_2013J", "FFF_2013J", "GGG_2013J"),
    2015: ("BBB_2014B", "DDD_2014B", "EEE_2014B", "FFF_2014B", "GGG_2014B"),
    2016: ("BBB_2014J", "DDD_2014J", "EEE_2014J", "FFF_2014J", "GGG_2014J"),
}


# --------------------------------------------------------------------------
# private
# --------------------------------------------------------------------------
def _is_score_value(col: str) -> bool:
    if col.startswith("BCS_") or not col.startswith("SC_"):
        return False
    if "__w" not in col:
        return False
    stem = col.split("__w", 1)[0]
    return any(stem.endswith("_" + s) for s in STATS)


def _n_of_score(col: str) -> str:
    stem, w = col.split("__w", 1)
    for s in STATS:
        if stem.endswith("_" + s):
            return stem[: -len(s)] + "n__w" + w
    raise KeyError(col)


def _is_score_bcs(col: str) -> bool:
    if not col.startswith("BCS_SC_") or "__s" not in col:
        return False
    stem = col.split("__s", 1)[0]
    return any(stem.endswith("_" + s) for s in STATS)


def private_drop_list(raw: dict) -> list:
    """Score columns with no usable (finite, n > 0) value on the training years."""
    y0 = PRIVATE_YEARS[0]
    dropped = []
    for col in raw[y0].columns:
        if col in ("SID", "grade_label"):
            continue
        if _is_score_value(col):
            ncol = _n_of_score(col)
            found = False
            for y in PRIVATE_TRAIN:
                if col not in raw[y].columns or ncol not in raw[y].columns:
                    continue
                n = pd.to_numeric(raw[y][ncol], errors="coerce").to_numpy(float)
                x = pd.to_numeric(raw[y][col], errors="coerce").to_numpy(float)
                ok = np.isfinite(x) & np.isfinite(n) & (n > 0)
                found = found or bool(ok.any())
            if not found:
                dropped.append(col)
        elif _is_score_bcs(col):
            found = False
            for y in PRIVATE_TRAIN:
                x = pd.to_numeric(raw[y][col], errors="coerce").to_numpy(float)
                found = found or bool(np.isfinite(x).any())
            if not found:
                dropped.append(col)
    return dropped


def build_private(src: str, out: str) -> None:
    base = os.path.join(src, "private_effect_v1", "unified", "K6")
    os.makedirs(os.path.join(out, "private"), exist_ok=True)
    widths = {}
    for T in TS:
        raw = {y: pd.read_csv(os.path.join(base, f"K6_T{T}_{y}.csv"), dtype={"SID": str})
               for y in PRIVATE_YEARS}
        dropped = private_drop_list(raw)
        keep = [c for c in raw[PRIVATE_YEARS[0]].columns if c not in dropped]
        widths[T] = len(keep) - 2
        for y in PRIVATE_YEARS:
            g = raw[y][keep]
            g.to_csv(os.path.join(out, "private", f"T{T}_{y}.csv"), index=False,
                     encoding="utf-8-sig")
        print(f"private T={T}: dropped {len(dropped)} columns, features {widths[T]}")
    return widths


# --------------------------------------------------------------------------
# oulad
# --------------------------------------------------------------------------
def _is_exam_score(col: str) -> bool:
    name = col.lower()
    if "exam" not in name:
        return False
    return ("_mean" in name) or ("_max" in name) or ("_last" in name)


def build_oulad(src: str, out: str) -> None:
    base = os.path.join(src, "oulad_effect_v1", "unified", "K6")
    os.makedirs(os.path.join(out, "oulad"), exist_ok=True)
    for T in TS:
        raw = {}
        for y in OULAD_TERM:
            parts = []
            for mp in OULAD_MPS[y]:
                df = pd.read_csv(os.path.join(base, f"K6_T{T}_{mp}.csv"), dtype={"SID": str})
                df = df.copy()
                df["SID"] = df["SID"].astype(str) + "::" + mp
                df["grade_label"] = pd.to_numeric(df["label_F"], errors="coerce").astype(int)
                df = df.drop(columns=["label_F"])
                parts.append(df)
            raw[y] = pd.concat(parts, axis=0, ignore_index=True)
        # exam-score columns are empty by construction
        feat = []
        for y in OULAD_TRAIN:
            for c in raw[y].columns:
                if c in ("SID", "grade_label") or _is_exam_score(c):
                    continue
                if c not in feat:
                    feat.append(c)
        train = pd.concat([raw[y] for y in OULAD_TRAIN], axis=0, ignore_index=True)
        keep = [c for c in feat if int(train[c].nunique(dropna=False)) > 1]
        for y, term in OULAD_TERM.items():
            g = raw[y].reindex(columns=["SID"] + keep + ["grade_label"])
            g.to_csv(os.path.join(out, "oulad", f"T{T}_{term}.csv"), index=False,
                     encoding="utf-8-sig")
        print(f"oulad   T={T}: features {len(keep)}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default=r"D:\Develop\Workshop\10_datasets\20_pipelines\private_rebuild")
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    args = ap.parse_args()
    build_private(args.src, args.out)
    build_oulad(args.src, args.out)


if __name__ == "__main__":
    main()