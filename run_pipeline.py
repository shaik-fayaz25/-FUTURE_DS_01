"""
=============================================================
  India Business Sales Performance Analytics
  Master Pipeline Runner
  Author: Data Analytics Team
  Date: June 2026
=============================================================
Run this single script to execute the entire pipeline:
  Step 1 → Generate raw dataset
  Step 2 → Clean & preprocess
  Step 3 → KPI analysis
  Step 4 → Generate visualizations
  Step 5 → Launch HTML dashboard
"""

import subprocess
import sys
import os
import copy

def run(script, label):
    print(f"\n{'='*62}")
    print(f"  *  {label}")
    print(f"{'='*62}")
    env = copy.copy(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        [sys.executable, script],
        capture_output=False,
        text=True,
        env=env
    )
    if result.returncode != 0:
        print(f"  X FAILED: {script}")
        sys.exit(1)
    print(f"  OK Done: {label}")

if __name__ == "__main__":
    if sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')

    print("\n" + "- " * 20)
    print("  INDIA SALES ANALYTICS - FULL PIPELINE")
    print("- " * 20)

    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    run("data/generate_dataset.py",        "STEP 1: Generate Synthetic Dataset")
    run("notebooks/01_data_cleaning.py",   "STEP 2: Data Cleaning & Preprocessing")
    run("notebooks/02_kpi_analysis.py",    "STEP 3: KPI Analysis & Insights")
    run("notebooks/03_visualizations.py",  "STEP 4: Generate Dashboard Charts")
    run("dashboard/generate_dashboard.py", "STEP 5: Build Interactive HTML Dashboard")

    print("\n" + "+ " * 20)
    print("  ALL STEPS COMPLETE!")
    print("  Raw data      -> data/raw/india_sales_raw.csv")
    print("  Cleaned data  -> data/cleaned/india_sales_cleaned.csv")
    print("  Reports       -> reports/")
    print("  Charts        -> images/")
    print("  Dashboard     -> dashboard/index.html")
    print("+ " * 20 + "\n")
