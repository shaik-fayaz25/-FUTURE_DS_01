"""
=============================================================
  India Business Sales Performance Analytics
  Data Cleaning & Preprocessing Script
  Author: Data Analytics Team
  Date: June 2026
=============================================================
Reads raw CSV → applies cleaning steps → saves cleaned CSV
Steps:
  1. Load raw data
  2. Handle missing values
  3. Remove duplicates
  4. Fix data types & date formatting
  5. Create derived / calculated columns
  6. Validate & summarise
  7. Save cleaned dataset
"""

import pandas as pd
import numpy as np
import os

# ── Configuration ────────────────────────────────────────────
RAW_PATH     = "data/raw/india_sales_raw.csv"
CLEANED_PATH = "data/cleaned/india_sales_cleaned.csv"
os.makedirs("data/cleaned", exist_ok=True)


# ════════════════════════════════════════════════════════════
# STEP 1 — Load Raw Dataset
# ════════════════════════════════════════════════════════════
print("=" * 60)
print("  INDIA SALES ANALYTICS — DATA CLEANING PIPELINE")
print("=" * 60)

df = pd.read_csv(RAW_PATH)
print(f"\n📥 Loaded raw dataset : {df.shape[0]} rows × {df.shape[1]} cols")
print(f"\n🔍 Initial Data Info:")
print(df.dtypes)
print(f"\n⚠️  Missing values per column:")
print(df.isnull().sum()[df.isnull().sum() > 0])


# ════════════════════════════════════════════════════════════
# STEP 2 — Handle Missing Values
# ════════════════════════════════════════════════════════════
print("\n─── STEP 2: Handling Missing Values ───────────────────")

# City: fill with "Unknown" then use State-mode imputation
city_missing_before = df["City"].isnull().sum()

# Use most-frequent city in that State to fill
city_mode_by_state = (
    df.groupby("State")["City"]
    .agg(lambda x: x.mode().iloc[0] if not x.mode().empty else "Unknown")
)
mask = df["City"].isnull()
df.loc[mask, "City"] = df.loc[mask, "State"].map(city_mode_by_state)

# Any remaining nulls (state also missing) → "Unknown"
df["City"].fillna("Unknown", inplace=True)
print(f"   City  : {city_missing_before} missing → filled using State mode")

# Profit: fill with median profit for that Category
profit_missing_before = df["Profit (INR)"].isnull().sum()
df["Profit (INR)"] = df.groupby("Category")["Profit (INR)"].transform(
    lambda x: x.fillna(x.median())
)
print(f"   Profit: {profit_missing_before} missing → filled with category median")

# Final check
remaining_nulls = df.isnull().sum().sum()
print(f"   ✅ Remaining nulls: {remaining_nulls}")


# ════════════════════════════════════════════════════════════
# STEP 3 — Remove Duplicates
# ════════════════════════════════════════════════════════════
print("\n─── STEP 3: Removing Duplicates ────────────────────────")
dupes_before = df.duplicated(subset=["Order ID"]).sum()
df.drop_duplicates(subset=["Order ID"], keep="first", inplace=True)
print(f"   Duplicate Order IDs removed : {dupes_before}")
print(f"   Rows after dedup            : {len(df)}")


# ════════════════════════════════════════════════════════════
# STEP 4 — Fix Data Types & Date Formatting
# ════════════════════════════════════════════════════════════
print("\n─── STEP 4: Data Types & Date Formatting ───────────────")

# Parse Order Date (format: DD-MM-YYYY)
df["Order Date"] = pd.to_datetime(df["Order Date"], format="%d-%m-%Y", errors="coerce")

# Drop rows where date couldn't be parsed
invalid_dates = df["Order Date"].isnull().sum()
df.dropna(subset=["Order Date"], inplace=True)
print(f"   Invalid / unparseable dates dropped : {invalid_dates}")

# Ensure numeric columns are float
for col in ["Unit Price (INR)", "Total Sales (INR)", "Profit (INR)"]:
    df[col] = pd.to_numeric(df[col], errors="coerce").round(2)

# Ensure Quantity is integer
df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce").fillna(1).astype(int)

# Strip whitespace from string columns
str_cols = ["Order ID", "Product Name", "Category", "Sub-Category",
            "City", "State", "Region"]
for col in str_cols:
    df[col] = df[col].astype(str).str.strip().str.title()

print("   ✅ Dates parsed, numeric types enforced, strings stripped")


# ════════════════════════════════════════════════════════════
# STEP 5 — Derived / Calculated Columns
# ════════════════════════════════════════════════════════════
print("\n─── STEP 5: Creating Derived Columns ───────────────────")

# Profit Margin %
df["Profit Margin (%)"] = ((df["Profit (INR)"] / df["Total Sales (INR)"]) * 100).round(2)

# Year, Month, Quarter, Day-of-Week
df["Year"]        = df["Order Date"].dt.year
df["Month"]       = df["Order Date"].dt.month
df["Month Name"]  = df["Order Date"].dt.strftime("%B")
df["Quarter"]     = df["Order Date"].dt.quarter.map({1:"Q1",2:"Q2",3:"Q3",4:"Q4"})
df["Day of Week"] = df["Order Date"].dt.day_name()

# Revenue per Unit (sanity check)
df["Revenue per Unit (INR)"] = (df["Total Sales (INR)"] / df["Quantity"]).round(2)

# Sales Band (ABC segmentation by order value)
bins   = [0, 2000, 10000, 50000, float("inf")]
labels = ["Small (<₹2K)", "Medium (₹2K–10K)", "Large (₹10K–50K)", "Enterprise (>₹50K)"]
df["Sales Band"] = pd.cut(df["Total Sales (INR)"], bins=bins, labels=labels)

print("   Added: Profit Margin (%), Year, Month, Month Name,")
print("          Quarter, Day of Week, Revenue per Unit, Sales Band")


# ════════════════════════════════════════════════════════════
# STEP 6 — Data Validation Checks
# ════════════════════════════════════════════════════════════
print("\n─── STEP 6: Data Validation ────────────────────────────")

# Flag negative profits (allowed — losses exist in real business)
neg_profit = (df["Profit (INR)"] < 0).sum()
print(f"   Orders with negative profit : {neg_profit}  (expected in real data)")

# Check Total Sales ≈ Unit Price × Quantity (tolerance ±15% for discounts)
df["_calc_sales"] = (df["Unit Price (INR)"] * df["Quantity"]).round(2)
mismatch = (abs(df["Total Sales (INR)"] - df["_calc_sales"]) > df["_calc_sales"] * 0.15).sum()
print(f"   Total Sales vs calc mismatch: {mismatch}")
df.drop(columns=["_calc_sales"], inplace=True)

# Valid regions
expected_regions = {"North", "South", "East", "West"}
invalid_regions  = set(df["Region"].unique()) - expected_regions
print(f"   Invalid regions detected    : {invalid_regions if invalid_regions else 'None ✅'}")


# ════════════════════════════════════════════════════════════
# STEP 7 — Final Summary & Save
# ════════════════════════════════════════════════════════════
print("\n─── STEP 7: Final Summary ──────────────────────────────")
print(f"   Final shape  : {df.shape[0]} rows × {df.shape[1]} columns")
print(f"   Date range   : {df['Order Date'].min().date()} → {df['Order Date'].max().date()}")
print(f"   Total Revenue: ₹{df['Total Sales (INR)'].sum():,.2f}")
print(f"   Total Profit : ₹{df['Profit (INR)'].sum():,.2f}")
print(f"   Avg Margin   : {df['Profit Margin (%)'].mean():.1f}%")

df.to_csv(CLEANED_PATH, index=False)
print(f"\n✅ Cleaned dataset saved → {CLEANED_PATH}")
print("=" * 60)
