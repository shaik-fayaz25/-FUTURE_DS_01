"""
=============================================================
  India Business Sales Performance Analytics
  Visualization & Dashboard Charts (Matplotlib / Seaborn)
  Author: Data Analytics Team
  Date: June 2026
=============================================================
Generates all charts used in the Power BI-style dashboard:
  1. KPI Summary Card (text visual)
  2. Monthly Revenue Trend (line chart)
  3. Sales by Region (donut + bar)
  4. Top 10 Products by Revenue (horizontal bar)
  5. Category Performance (grouped bar)
  6. State-level Heatmap
  7. Profit Margin by Category (bar)
  8. Sales Band Distribution (pie)
  9. Quarter-over-Quarter Trend
 10. Sub-category Revenue Breakdown

All charts saved to images/ folder
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import seaborn as sns
import os
import warnings
warnings.filterwarnings("ignore")

# ── Configuration ────────────────────────────────────────────
CLEANED_PATH = "data/cleaned/india_sales_cleaned.csv"
IMG_DIR      = "images"
os.makedirs(IMG_DIR, exist_ok=True)

df = pd.read_csv(CLEANED_PATH, parse_dates=["Order Date"])

# ── Global Style ─────────────────────────────────────────────
PALETTE_MAIN   = ["#1B4F72", "#2E86C1", "#AED6F1", "#E74C3C", "#F39C12",
                  "#27AE60", "#8E44AD", "#D35400", "#2ECC71", "#3498DB"]
PALETTE_REGION = {"North": "#1B4F72", "South": "#27AE60",
                  "East":  "#E74C3C", "West":  "#F39C12"}

plt.rcParams.update({
    "figure.facecolor":  "#0D1117",
    "axes.facecolor":    "#161B22",
    "axes.edgecolor":    "#30363D",
    "axes.labelcolor":   "#C9D1D9",
    "xtick.color":       "#8B949E",
    "ytick.color":       "#8B949E",
    "text.color":        "#C9D1D9",
    "grid.color":        "#21262D",
    "grid.linestyle":    "--",
    "grid.alpha":        0.5,
    "font.family":       "DejaVu Sans",
    "font.size":         11,
})

def inr(val):
    """Format number as ₹ Indian notation (Lakhs/Crores)."""
    if val >= 1e7:
        return f"₹{val/1e7:.2f}Cr"
    elif val >= 1e5:
        return f"₹{val/1e5:.2f}L"
    else:
        return f"₹{val:,.0f}"

def save_fig(name, dpi=150):
    path = f"{IMG_DIR}/{name}.png"
    plt.savefig(path, dpi=dpi, bbox_inches="tight",
                facecolor=plt.rcParams["figure.facecolor"])
    plt.close()
    print(f"   ✅ Saved: {path}")


# ════════════════════════════════════════════════════════════
# CHART 1 — KPI SUMMARY CARD
# ════════════════════════════════════════════════════════════
print("📊 Generating Chart 1: KPI Summary Card...")

total_revenue = df["Total Sales (INR)"].sum()
total_profit  = df["Profit (INR)"].sum()
total_orders  = df["Order ID"].nunique()
aov           = total_revenue / total_orders
margin        = total_profit / total_revenue * 100

kpis = [
    ("💰 Total Revenue",  inr(total_revenue), "#2E86C1"),
    ("📈 Total Profit",   inr(total_profit),  "#27AE60"),
    ("📊 Profit Margin",  f"{margin:.1f}%",   "#F39C12"),
    ("🛒 Total Orders",   f"{total_orders:,}","#8E44AD"),
    ("💳 Avg Order Value",inr(aov),           "#E74C3C"),
]

fig, axes = plt.subplots(1, 5, figsize=(20, 4))
fig.patch.set_facecolor("#0D1117")

for ax, (label, value, color) in zip(axes, kpis):
    ax.set_facecolor("#161B22")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.axis("off")

    # Glow box
    for offset in [0.03, 0.02, 0.01]:
        rect = mpatches.FancyBboxPatch(
            (offset, offset), 1-2*offset, 1-2*offset,
            boxstyle="round,pad=0.05", linewidth=1.5,
            edgecolor=color, facecolor="none", alpha=0.15
        )
        ax.add_patch(rect)

    ax.text(0.5, 0.65, value, ha="center", va="center",
            fontsize=20, fontweight="bold", color=color)
    ax.text(0.5, 0.28, label, ha="center", va="center",
            fontsize=10, color="#8B949E")

    # Accent line
    ax.plot([0.1, 0.9], [0.10, 0.10], color=color, linewidth=2, alpha=0.7)

plt.suptitle("India Sales Performance — Key Metrics Dashboard",
             fontsize=14, fontweight="bold", color="#C9D1D9", y=1.02)
plt.tight_layout(pad=1.5)
save_fig("01_kpi_cards")


# ════════════════════════════════════════════════════════════
# CHART 2 — MONTHLY REVENUE TREND
# ════════════════════════════════════════════════════════════
print("📊 Generating Chart 2: Monthly Sales Trend...")

monthly = (
    df.groupby(["Year", "Month", "Month Name"])
    .agg(Revenue=("Total Sales (INR)", "sum"),
         Profit=("Profit (INR)", "sum"))
    .reset_index()
    .sort_values(["Year", "Month"])
)
monthly["Period"] = monthly["Month Name"].str[:3] + " " + monthly["Year"].astype(str).str[-2:]

fig, ax = plt.subplots(figsize=(16, 6))

years  = sorted(monthly["Year"].unique())
colors = ["#2E86C1", "#27AE60", "#E74C3C"]

for yr, col in zip(years, colors):
    sub = monthly[monthly["Year"] == yr]
    ax.plot(sub["Period"], sub["Revenue"]/1e5, marker="o",
            linewidth=2.5, color=col, label=str(yr), markersize=6)
    ax.fill_between(sub["Period"], sub["Revenue"]/1e5,
                    alpha=0.08, color=col)

# Diwali annotation
max_row = monthly.loc[monthly["Revenue"].idxmax()]
max_idx = monthly.index.get_loc(monthly["Revenue"].idxmax())
ax.annotate(f"🎆 Diwali Peak\n{inr(max_row['Revenue'])}",
            xy=(max_idx, max_row["Revenue"]/1e5),
            xytext=(max_idx - 2, max_row["Revenue"]/1e5 + 3),
            fontsize=9, color="#F39C12",
            arrowprops=dict(arrowstyle="->", color="#F39C12", lw=1.5))

ax.set_title("Monthly Revenue Trend (2023–2025)",
             fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Month–Year", fontsize=11)
ax.set_ylabel("Revenue (₹ Lakhs)", fontsize=11)
ax.tick_params(axis="x", rotation=45)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:.0f}L"))
ax.legend(title="Year", framealpha=0.3)
ax.grid(True, alpha=0.3)
plt.tight_layout()
save_fig("02_monthly_trend")


# ════════════════════════════════════════════════════════════
# CHART 3 — SALES BY REGION (Donut + Bar)
# ════════════════════════════════════════════════════════════
print("📊 Generating Chart 3: Sales by Region...")

region_df = (
    df.groupby("Region")
    .agg(Revenue=("Total Sales (INR)", "sum"),
         Profit=("Profit (INR)", "sum"),
         Orders=("Order ID", "count"))
    .sort_values("Revenue", ascending=False)
    .reset_index()
)
region_df["Margin"] = region_df["Profit"] / region_df["Revenue"] * 100

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

# Donut
colors_r = [PALETTE_REGION[r] for r in region_df["Region"]]
wedges, texts, autotexts = ax1.pie(
    region_df["Revenue"],
    labels=region_df["Region"],
    autopct="%1.1f%%",
    colors=colors_r,
    startangle=90,
    pctdistance=0.82,
    wedgeprops=dict(width=0.55, edgecolor="#0D1117", linewidth=2)
)
for t in texts:    t.set_color("#C9D1D9"); t.set_fontsize(11)
for a in autotexts: a.set_color("white"); a.set_fontweight("bold")
ax1.set_title("Revenue Share by Region", fontsize=13, fontweight="bold")
ax1.text(0, 0, inr(total_revenue), ha="center", va="center",
         fontsize=13, fontweight="bold", color="#C9D1D9")

# Profit Margin comparison bar
bars = ax2.barh(region_df["Region"], region_df["Margin"],
                color=colors_r, edgecolor="#0D1117", linewidth=1.5, height=0.55)
for bar, val in zip(bars, region_df["Margin"]):
    ax2.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
             f"{val:.1f}%", va="center", fontsize=11, fontweight="bold",
             color="#C9D1D9")
ax2.set_title("Profit Margin by Region (%)", fontsize=13, fontweight="bold")
ax2.set_xlabel("Profit Margin (%)")
ax2.set_xlim(0, region_df["Margin"].max() * 1.25)
ax2.grid(True, axis="x", alpha=0.3)

plt.suptitle("Regional Sales Analysis", fontsize=15, fontweight="bold",
             color="#C9D1D9", y=1.02)
plt.tight_layout()
save_fig("03_region_analysis")


# ════════════════════════════════════════════════════════════
# CHART 4 — TOP 10 PRODUCTS BY REVENUE
# ════════════════════════════════════════════════════════════
print("📊 Generating Chart 4: Top 10 Products...")

top_p = (
    df.groupby(["Product Name", "Category"])
    .agg(Revenue=("Total Sales (INR)", "sum"),
         Units=("Quantity", "sum"))
    .reset_index()
    .sort_values("Revenue", ascending=False)
    .head(10)
)

fig, ax = plt.subplots(figsize=(14, 7))
cat_colors = {c: PALETTE_MAIN[i] for i, c in enumerate(df["Category"].unique())}
bar_colors = [cat_colors.get(c, "#3498DB") for c in top_p["Category"]]

bars = ax.barh(top_p["Product Name"], top_p["Revenue"]/1e5,
               color=bar_colors, edgecolor="#0D1117", linewidth=1, height=0.65)

for bar, (_, row) in zip(bars, top_p.iterrows()):
    ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
            inr(row["Revenue"]), va="center", fontsize=9.5, color="#C9D1D9")

legend_patches = [mpatches.Patch(color=cat_colors[c], label=c)
                  for c in top_p["Category"].unique()]
ax.legend(handles=legend_patches, loc="lower right",
          framealpha=0.3, fontsize=9)

ax.set_title("Top 10 Products by Revenue", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Revenue (₹ Lakhs)")
ax.invert_yaxis()
ax.grid(True, axis="x", alpha=0.3)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:.0f}L"))
plt.tight_layout()
save_fig("04_top_products")


# ════════════════════════════════════════════════════════════
# CHART 5 — CATEGORY PERFORMANCE (Revenue + Margin)
# ════════════════════════════════════════════════════════════
print("📊 Generating Chart 5: Category Performance...")

cat_df = (
    df.groupby("Category")
    .agg(Revenue=("Total Sales (INR)", "sum"),
         Profit=("Profit (INR)", "sum"),
         Orders=("Order ID", "count"))
    .assign(Margin=lambda x: x.Profit / x.Revenue * 100)
    .reset_index()
    .sort_values("Revenue", ascending=False)
)

fig, ax1 = plt.subplots(figsize=(13, 6))
ax2 = ax1.twinx()

x = np.arange(len(cat_df))
bar_w = 0.55

bars = ax1.bar(x, cat_df["Revenue"]/1e5, bar_w,
               color=PALETTE_MAIN[:len(cat_df)],
               edgecolor="#0D1117", linewidth=1, alpha=0.9, label="Revenue")
ax2.plot(x, cat_df["Margin"], "o--", color="#F39C12",
         linewidth=2.5, markersize=9, label="Profit Margin %", zorder=5)

for bar, val in zip(bars, cat_df["Revenue"]/1e5):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
             f"₹{val:.0f}L", ha="center", fontsize=8.5, color="#C9D1D9")

for xi, m in zip(x, cat_df["Margin"]):
    ax2.text(xi, m + 0.8, f"{m:.1f}%", ha="center", fontsize=8.5,
             color="#F39C12", fontweight="bold")

ax1.set_xticks(x)
ax1.set_xticklabels(cat_df["Category"], rotation=20, ha="right")
ax1.set_ylabel("Revenue (₹ Lakhs)", color="#2E86C1")
ax2.set_ylabel("Profit Margin (%)", color="#F39C12")
ax1.set_title("Category Performance: Revenue vs Profit Margin",
              fontsize=13, fontweight="bold", pad=15)
ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:.0f}L"))

lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc="upper right", framealpha=0.3)
ax1.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
save_fig("05_category_performance")


# ════════════════════════════════════════════════════════════
# CHART 6 — TOP 10 STATES BY REVENUE
# ════════════════════════════════════════════════════════════
print("📊 Generating Chart 6: State-level Revenue...")

state_df = (
    df.groupby(["State", "Region"])
    .agg(Revenue=("Total Sales (INR)", "sum"),
         Profit=("Profit (INR)", "sum"))
    .reset_index()
    .sort_values("Revenue", ascending=False)
    .head(10)
)
state_df["Margin"] = state_df["Profit"] / state_df["Revenue"] * 100

fig, ax = plt.subplots(figsize=(14, 7))
sc = [PALETTE_REGION[r] for r in state_df["Region"]]
bars = ax.bar(state_df["State"], state_df["Revenue"]/1e5,
              color=sc, edgecolor="#0D1117", linewidth=1.2, width=0.65)

ax2 = ax.twinx()
ax2.plot(state_df["State"], state_df["Margin"], "D--",
         color="#F39C12", linewidth=2, markersize=7)

for bar, val in zip(bars, state_df["Revenue"]/1e5):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
            f"₹{val:.0f}L", ha="center", fontsize=9, color="#C9D1D9")

legend_patches = [mpatches.Patch(color=v, label=k)
                  for k, v in PALETTE_REGION.items()]
ax.legend(handles=legend_patches, framealpha=0.3, fontsize=9, title="Region")
ax.set_xlabel("State")
ax.set_ylabel("Revenue (₹ Lakhs)", color="#2E86C1")
ax2.set_ylabel("Profit Margin (%)", color="#F39C12")
ax.set_title("Top 10 States — Revenue & Margin",
             fontsize=13, fontweight="bold", pad=15)
ax.tick_params(axis="x", rotation=30)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:.0f}L"))
ax.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
save_fig("06_state_performance")


# ════════════════════════════════════════════════════════════
# CHART 7 — QUARTERLY TREND
# ════════════════════════════════════════════════════════════
print("📊 Generating Chart 7: Quarterly Trend...")

qtr = (
    df.groupby(["Year", "Quarter"])
    .agg(Revenue=("Total Sales (INR)", "sum"),
         Profit=("Profit (INR)", "sum"))
    .reset_index()
)
qtr["Label"] = "Q" + qtr["Quarter"].astype(str).str[-1] + " " + qtr["Year"].astype(str)

fig, ax = plt.subplots(figsize=(13, 6))
ax2 = ax.twinx()

x    = np.arange(len(qtr))
bars = ax.bar(x, qtr["Revenue"]/1e5, 0.5,
              color=PALETTE_MAIN[:len(qtr)], edgecolor="#0D1117", linewidth=1)
ax2.plot(x, qtr["Profit"]/1e5, "s-", color="#27AE60",
         linewidth=2.5, markersize=8, label="Profit")

ax.set_xticks(x)
ax.set_xticklabels(qtr["Label"], rotation=30)
ax.set_ylabel("Revenue (₹ Lakhs)")
ax2.set_ylabel("Profit (₹ Lakhs)", color="#27AE60")
ax.set_title("Quarter-over-Quarter Revenue & Profit",
             fontsize=13, fontweight="bold", pad=15)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:.0f}L"))
ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:.0f}L"))
ax.grid(True, axis="y", alpha=0.3)
plt.tight_layout()
save_fig("07_quarterly_trend")


# ════════════════════════════════════════════════════════════
# CHART 8 — PROFIT MARGIN HEATMAP (Category × Region)
# ════════════════════════════════════════════════════════════
print("📊 Generating Chart 8: Profit Margin Heatmap...")

pivot = (
    df.groupby(["Category", "Region"])
    .apply(lambda x: (x["Profit (INR)"].sum() / x["Total Sales (INR)"].sum() * 100))
    .unstack(fill_value=0)
    .round(1)
)

fig, ax = plt.subplots(figsize=(10, 6))
sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlOrRd",
            linewidths=0.8, linecolor="#0D1117",
            ax=ax, cbar_kws={"label": "Profit Margin (%)", "shrink": 0.8},
            annot_kws={"size": 11, "weight": "bold"})
ax.set_title("Profit Margin (%) — Category × Region",
             fontsize=13, fontweight="bold", pad=15)
ax.set_ylabel("Category", fontsize=11)
ax.set_xlabel("Region", fontsize=11)
plt.tight_layout()
save_fig("08_margin_heatmap")


# ════════════════════════════════════════════════════════════
# CHART 9 — SALES BAND DISTRIBUTION (Pie)
# ════════════════════════════════════════════════════════════
print("📊 Generating Chart 9: Sales Band Distribution...")

band_df = df["Sales Band"].value_counts()

fig, ax = plt.subplots(figsize=(9, 7))
wedges, texts, autotexts = ax.pie(
    band_df.values,
    labels=band_df.index,
    autopct="%1.1f%%",
    colors=PALETTE_MAIN[:len(band_df)],
    startangle=120,
    pctdistance=0.80,
    wedgeprops=dict(edgecolor="#0D1117", linewidth=2)
)
for t in texts:     t.set_color("#C9D1D9"); t.set_fontsize(10)
for a in autotexts: a.set_color("white"); a.set_fontweight("bold")
ax.set_title("Order Distribution by Sales Band",
             fontsize=13, fontweight="bold")
plt.tight_layout()
save_fig("09_sales_band")


# ════════════════════════════════════════════════════════════
# CHART 10 — SUB-CATEGORY REVENUE (Top 15)
# ════════════════════════════════════════════════════════════
print("📊 Generating Chart 10: Sub-category Revenue...")

subcat_df = (
    df.groupby(["Sub-Category", "Category"])
    .agg(Revenue=("Total Sales (INR)", "sum"))
    .reset_index()
    .sort_values("Revenue", ascending=False)
    .head(15)
)

fig, ax = plt.subplots(figsize=(13, 7))
colors_sc = [cat_colors.get(c, "#3498DB") for c in subcat_df["Category"]]
bars = ax.barh(subcat_df["Sub-Category"], subcat_df["Revenue"]/1e5,
               color=colors_sc, edgecolor="#0D1117", linewidth=1, height=0.6)

for bar, (_, row) in zip(bars, subcat_df.iterrows()):
    ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
            inr(row["Revenue"]), va="center", fontsize=9, color="#C9D1D9")

legend_patches = [mpatches.Patch(color=cat_colors[c], label=c)
                  for c in subcat_df["Category"].unique() if c in cat_colors]
ax.legend(handles=legend_patches, framealpha=0.3, fontsize=9, title="Category")
ax.set_title("Top 15 Sub-Categories by Revenue",
             fontsize=13, fontweight="bold", pad=15)
ax.set_xlabel("Revenue (₹ Lakhs)")
ax.invert_yaxis()
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"₹{x:.0f}L"))
ax.grid(True, axis="x", alpha=0.3)
plt.tight_layout()
save_fig("10_subcategory_revenue")


print(f"\n✅ All 10 charts saved to → {IMG_DIR}/")
print("=" * 60)
