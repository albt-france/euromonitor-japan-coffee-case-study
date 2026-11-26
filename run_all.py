"""Re-run the whole study from the repository root:  python run_all.py [--collect]

Without --collect the derived public tables already in data/public/ are used (no network needed).
With --collect: downloads the public sources again (polite, cached in data/raw/); the OpenStreetMap step needs the
Geofabrik Kanto extract (about 525 MB) for Tokyo, and Overpass for the other cities.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(*args: str, allow_fail: bool = False) -> None:
    print("\n>>", " ".join(args), flush=True)
    r = subprocess.run([sys.executable, *args], cwd=ROOT)
    if r.returncode and not allow_fail:
        raise SystemExit(f"step failed: {' '.join(args)}")


if __name__ == "__main__":
    if "--collect" in sys.argv:
        run("src/collect_public.py")
        run("src/osm_frame.py")
    run("src/simulate_fieldwork.py")
    run("src/run_sql.py", allow_fail=True)       # first pass: the workbook check (X01) may refer to an older build
    run("src/build_workbook.py")
    run("src/run_sql.py")                        # second pass: every test must pass
    run("src/key_numbers.py")
    run("src/charts.py")
    run("src/build_dashboard.py")
    run("src/build_pdf.py")
    run("-m", "jupyter", "nbconvert", "--to", "notebook", "--execute", "--inplace", "notebooks/japan_coffee_market.ipynb")
    if (ROOT / "data" / "_hidden_truth.csv").exists():
        run("src/compare_truth.py")
