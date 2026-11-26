"""Local check only: compare the hidden truth of the simulation (data/_hidden_truth.csv, never published) with what the
analysis found (tests E1..E8 in data/output/tests.csv). Run from the repository root:  python src/compare_truth.py
"""
from __future__ import annotations

import sys

import pandas as pd

from common import DATA, OUT

sys.stdout.reconfigure(encoding="utf-8")
p = DATA / "_hidden_truth.csv"
if not p.exists():
    print("no hidden truth file (normal in the published repository)")
    sys.exit(0)
truth = pd.read_csv(p)
tests = pd.read_csv(OUT / "tests.csv")
bad = 0
for t in truth.itertuples():
    hit = tests[tests.test.str.startswith(t.event + " ")]
    ok = len(hit) == 1 and bool(hit.passed.iloc[0])
    bad += not ok
    print(f"{t.event} {'FOUND' if ok else 'MISSED'} | truth: {t.truth[:70]} | found: {hit.detail.iloc[0] if len(hit) else '-'}")
sys.exit(1 if bad else 0)
