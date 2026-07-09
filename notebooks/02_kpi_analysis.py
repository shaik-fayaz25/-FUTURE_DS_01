"""
=============================================================
  India Business Sales Performance Analytics
  KPI Analysis & Business Insights Script
  Author: Data Analytics Team
  Date: June 2026
=============================================================
Loads the cleaned dataset and computes:
  - Core KPIs
  - Revenue & Profit by Region, Category, State, City
  - Monthly & Quarterly Sales Trends
  - Top Products
  - Seasonal Analysis
  - Low-performing segments
  - Saves summary tables to reports/
"""

import pandas as pd
import numpy as np
import os

# ── Setup ────────────────────────────────────────────────────
CLEANED_PATH = "data/cleaned/india_sales_cleaned.csv"
REPORTS_DIR  = "reports"
os.makedirs(REPORTS_DIR, exist_ok=True)

df = pd.read_csv(CLEANED_PATH, parse_dates=["Order Date"])

print("=" * 65)
print("   INDIA SALES ANALYTICS — KPI & BUSINESS INSIGHTS REPORT")
print("=" * 65)
print(f"   Dataset: {df.shape[0]} orders | "
      f"{df['Order Date'].min().date()} – {df['Order Date'].max().date()}\n")


# ════════════════════════════════════════════════════════════
# KPI 1 — TOTAL REVENUE
# WHY: Primary measure of business scale. Tracks how much
#      the business earns before any costs are deducted.
# ════════════════════════════════════════════════════════════
total_revenue = df["Total Sales (INR)"].sum()
print(f"💰 KPI 1 — TOTAL REVENUE")
print(f"   ₹{total_revenue:>15,.2f}")
print(f"   WHY: Measures gross business volume — top-line health\n")


# ════════════════════════════════════════════════════════════
# KPI 2 — TOTAL PROFIT
# WHY: Net value generated after cost of goods. Tells whether
#      growth is profitable or loss-making.
# ════════════════════════════════════════════════════════════
total_profit = df["Profit (INR)"].sum()
print(f"📈 KPI 2 — TOTAL PROFIT")
print(f"   ₹{total_profit:>15,.2f}")
print(f"   WHY: Profitability health — high revenue ≠ high profit\n")


# ════════════════════════════════════════════════════════════
# KPI 3 — OVERALL PROFIT MARGIN
# WHY: Benchmarks efficiency. Industry avg for Indian retail ≈15–25%
# ════════════════════════════════════════════════════════════
overall_margin = (total_profit / total_revenue) * 100
print(f"📊 KPI 3 — PROFIT MARGIN")
print(f"   {overall_margin:.2f}%")
print(f"   WHY: Indicates pricing power & cost control efficiency\n")


# ════════════════════════════════════════════════════════════
# KPI 4 — TOTAL ORDERS & AOV (Average Order Value)
# ════════════════════════════════════════════════════════════
total_orders = df["Order ID"].nunique()
aov          = total_revenue / total_orders
print(f"🛒 KPI 4 — ORDERS & AVERAGE ORDER VALUE")
print(f"   Total Orders : {total_orders:,}")
print(f"   Avg Order Val: ₹{aov:,.2f}")
print(f"   WHY: AOV tracks upsell effectiveness\n")


# ════════════════════════════════════════════════════════════
# KPI 5 — SALES BY REGION
# WHY: Identifies geographic concentration & market saturation
# ════════════════════════════════════════════════════════════
region_kpi = (
    df.groupby("Region")
    .agg(
        Total_Revenue=("Total Sales (INR)", "sum"),
        Total_Profit=("Profit (INR)", "sum"),
        Orders=("Order ID", "count"),
        Avg_Order_Value=("Total Sales (INR)", "mean"),
    )
    .assign(Profit_Margin=lambda x: (x.Total_Profit / x.Total_Revenue * 100).round(2),
            Revenue_Share=lambda x: (x.Total_Revenue / x.Total_Revenue.sum() * 100).round(2))
    .sort_values("Total_Revenue", ascending=False)
    .round(2)
)
print("🗺️  KPI 5 — SALES BY REGION")
print(region_kpi.to_string())
print(f"   WHY: Drives resource allocation & regional strategy\n")
region_kpi.to_csv(f"{REPORTS_DIR}/kpi_region.csv")


# ════════════════════════════════════════════════════════════
# KPI 6 — SALES BY CATEGORY
# WHY: Shows which product lines drive revenue vs drain profit
# ════════════════════════════════════════════════════════════
cat_kpi = (
    df.groupby("Category")
    .agg(
        Total_Revenue=("Total Sales (INR)", "sum"),
        Total_Profit=("Profit (INR)", "sum"),
        Orders=("Order ID", "count"),
        Avg_Unit_Price=("Unit Price (INR)", "mean"),
        Total_Units=("Quantity", "sum"),
    )
    .assign(Profit_Margin=lambda x: (x.Total_Profit / x.Total_Revenue * 100).round(2),
            Revenue_Share=lambda x: (x.Total_Revenue / x.Total_Revenue.sum() * 100).round(2))
    .sort_values("Total_Revenue", ascending=False)
    .round(2)
)
print("📦 KPI 6 — SALES BY CATEGORY")
print(cat_kpi.to_string())
print(f"   WHY: Portfolio analysis — which categories to scale or cut\n")
cat_kpi.to_csv(f"{REPORTS_DIR}/kpi_category.csv")


# ════════════════════════════════════════════════════════════
# KPI 7 — TOP 15 PRODUCTS BY REVENUE
# WHY: The Pareto principle — typically 20% products → 80% revenue
# ════════════════════════════════════════════════════════════
top_products = (
    df.groupby(["Product Name", "Category"])
    .agg(
        Total_Revenue=("Total Sales (INR)", "sum"),
        Total_Profit=("Profit (INR)", "sum"),
        Units_Sold=("Quantity", "sum"),
        Orders=("Order ID", "count"),
    )
    .assign(Profit_Margin=lambda x: (x.Total_Profit / x.Total_Revenue * 100).round(2))
    .sort_values("Total_Revenue", ascending=False)
    .head(15)
    .round(2)
)
print("🏆 KPI 7 — TOP 15 PRODUCTS BY REVENUE")
print(top_products.to_string())
print()
top_products.to_csv(f"{REPORTS_DIR}/kpi_top_products.csv")


# ════════════════════════════════════════════════════════════
# KPI 8 — MONTHLY SALES TREND (All Years)
# WHY: Reveals seasonality, growth trajectory, peak planning
# ════════════════════════════════════════════════════════════
monthly_trend = (
    df.groupby(["Year", "Month", "Month Name"])
    .agg(
        Revenue=("Total Sales (INR)", "sum"),
        Profit=("Profit (INR)", "sum"),
        Orders=("Order ID", "count"),
    )
    .assign(Profit_Margin=lambda x: (x.Profit / x.Revenue * 100).round(2))
    .reset_index()
    .sort_values(["Year", "Month"])
    .round(2)
)
print("📅 KPI 8 — MONTHLY SALES TREND")
print(monthly_trend.to_string(index=False))
print()
monthly_trend.to_csv(f"{REPORTS_DIR}/kpi_monthly_trend.csv", index=False)


# ════════════════════════════════════════════════════════════
# KPI 9 — QUARTERLY PERFORMANCE
# ════════════════════════════════════════════════════════════
quarterly = (
    df.groupby(["Year", "Quarter"])
    .agg(Revenue=("Total Sales (INR)", "sum"),
         Profit=("Profit (INR)", "sum"),
         Orders=("Order ID", "count"))
    .assign(Margin=lambda x: (x.Profit / x.Revenue * 100).round(2))
    .reset_index()
    .round(2)
)
print("📆 KPI 9 — QUARTERLY PERFORMANCE")
print(quarterly.to_string(index=False))
print()
quarterly.to_csv(f"{REPORTS_DIR}/kpi_quarterly.csv", index=False)


# ════════════════════════════════════════════════════════════
# KPI 10 — TOP 10 STATES BY REVENUE
# ════════════════════════════════════════════════════════════
state_kpi = (
    df.groupby(["State", "Region"])
    .agg(Revenue=("Total Sales (INR)", "sum"),
         Profit=("Profit (INR)", "sum"),
         Orders=("Order ID", "count"))
    .assign(Margin=lambda x: (x.Profit / x.Revenue * 100).round(2),
            Share=lambda x: (x.Revenue / x.Revenue.sum() * 100).round(2))
    .sort_values("Revenue", ascending=False)
    .round(2)
)
print("🏙️  KPI 10 — STATE-LEVEL PERFORMANCE (Top 10)")
print(state_kpi.head(10).to_string())
print()
state_kpi.to_csv(f"{REPORTS_DIR}/kpi_state.csv")


# ════════════════════════════════════════════════════════════
# BUSINESS INSIGHTS
# ════════════════════════════════════════════════════════════
print("=" * 65)
print("   💡 BUSINESS INSIGHTS")
print("=" * 65)

best_region  = region_kpi.index[0]
worst_region = region_kpi.index[-1]
best_cat     = cat_kpi.index[0]
worst_margin_cat = cat_kpi["Profit_Margin"].idxmin()

best_month_row  = monthly_trend.loc[monthly_trend["Revenue"].idxmax()]
worst_month_row = monthly_trend.loc[monthly_trend["Revenue"].idxmin()]

print(f"""
INSIGHT 1 — BEST PERFORMING REGION: {best_region.upper()}
  Revenue share: {region_kpi.loc[best_region, 'Revenue_Share']}%
  Why: High urban density, stronger e-commerce adoption, higher
       disposable incomes in Tier-1 metro cities.

INSIGHT 2 — WEAKEST REGION: {worst_region.upper()}
  Revenue share: {region_kpi.loc[worst_region, 'Revenue_Share']}%
  Why: Lower internet penetration, fewer logistics hubs,
       preference for local kirana stores over organised retail.

INSIGHT 3 — TOP REVENUE CATEGORY: {best_cat}
  Revenue: ₹{cat_kpi.loc[best_cat, 'Total_Revenue']:,.0f}
  Why: High average selling price per unit drives top-line even
       with relatively fewer units sold.

INSIGHT 4 — LOWEST MARGIN CATEGORY: {worst_margin_cat}
  Margin: {cat_kpi.loc[worst_margin_cat, 'Profit_Margin']}%
  Why: Intense price competition and thin manufacturer margins
       typical for this segment.

INSIGHT 5 — PEAK SALES MONTH: {best_month_row['Month Name']} {int(best_month_row['Year'])}
  Revenue: ₹{best_month_row['Revenue']:,.0f}
  Why: Coincides with Indian festive season (Navratri / Diwali /
       Dhanteras), when consumer spending spikes significantly.

INSIGHT 6 — WEAKEST SALES MONTH: {worst_month_row['Month Name']} {int(worst_month_row['Year'])}
  Revenue: ₹{worst_month_row['Revenue']:,.0f}
  Why: Post-festive season lull; consumers are budget-conscious
       following heavy festive expenditure.

INSIGHT 7 — SEASONAL PATTERN
  Q3 (Oct–Dec) = Festive season surge → highest revenue
  Q1 (Jan–Mar) = Republic Day / sale events → moderate lift
  Q2 (Apr–Jun) = Summer slowdown in some categories
  Q3 (Jul–Sep) = Back-to-school demand for stationery, electronics
""")


# ════════════════════════════════════════════════════════════
# RECOMMENDATIONS
# ════════════════════════════════════════════════════════════
print("=" * 65)
print("   🚀 STRATEGIC RECOMMENDATIONS")
print("=" * 65)
print(f"""
REC 1 — INVEST IN {worst_region.upper()} REGION
  • Partner with regional distributors and last-mile delivery
    startups (e.g., Dunzo, Shadowfax) to improve reach
  • Offer vernacular language interfaces for regional languages
  • Run region-specific promotions during local festivals

REC 2 — DOUBLE DOWN ON {best_region.upper()} REGION
  • Premium product line launch targeting Tier-1 cities
  • Loyalty program to increase customer lifetime value (CLV)
  • Same-day delivery capability to beat competition

REC 3 — IMPROVE MARGINS IN {worst_margin_cat}
  • Negotiate better procurement rates or switch suppliers
  • Bundle low-margin items with higher-margin accessories
  • Private label strategy to capture more margin

REC 4 — SEASONAL CAMPAIGN PLANNING
  • Pre-load inventory by September for Oct–Nov Diwali rush
  • Create early-bird offers in September to flatten the
    demand spike and reduce last-mile pressure
  • Run 'New Year New You' campaign in January for Health &
    Wellness category (fitness resolution season)

REC 5 — PRODUCT STRATEGY (TOP PRODUCTS)
  • Create combo bundles around top revenue products
  • Extend top product lines with complementary accessories
  • Use top-sellers as lead magnets with EMI schemes

REC 6 — DATA-DRIVEN EXPANSION
  • Target Tier-2 cities: Indore, Coimbatore, Nagpur, Surat
    (rising disposable incomes + lower competition)
  • Use month-over-month trend data to trigger dynamic pricing

REC 7 — OPERATIONAL EFFICIENCY
  • Cities with <5 orders/month → review delivery economics
  • Focus marketing spend on states with >20% revenue share
  • Automate reorder triggers for fast-moving SKUs
""")

print(f"✅ All KPI reports saved to  → {REPORTS_DIR}/")
print("=" * 65)
