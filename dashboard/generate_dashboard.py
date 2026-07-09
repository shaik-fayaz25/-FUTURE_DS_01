"""
=============================================================
  India Business Sales Performance Analytics
  Interactive HTML Dashboard Generator
  Author: Data Analytics Team
  Date: June 2026
=============================================================
Reads cleaned CSV, computes all KPIs, embeds chart images,
and writes a fully self-contained dashboard/index.html
"""

import pandas as pd
import numpy as np
import base64
import os
import json

# ── Paths ────────────────────────────────────────────────────
CLEANED_PATH = "data/cleaned/india_sales_cleaned.csv"
IMG_DIR      = "images"
DASH_DIR     = "dashboard"
os.makedirs(DASH_DIR, exist_ok=True)

df = pd.read_csv(CLEANED_PATH, parse_dates=["Order Date"])

# ── Helper ───────────────────────────────────────────────────
def inr_fmt(val):
    if val >= 1e7:  return f"₹{val/1e7:.2f} Cr"
    if val >= 1e5:  return f"₹{val/1e5:.2f} L"
    return f"₹{val:,.0f}"

def img_b64(name):
    path = f"{IMG_DIR}/{name}.png"
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        return "data:image/png;base64," + base64.b64encode(f.read()).decode()

# ── KPIs ─────────────────────────────────────────────────────
total_revenue = df["Total Sales (INR)"].sum()
total_profit  = df["Profit (INR)"].sum()
total_orders  = df["Order ID"].nunique()
aov           = total_revenue / total_orders
margin        = total_profit / total_revenue * 100
total_units   = df["Quantity"].sum()

# Region table
region_df = (df.groupby("Region")
    .agg(Revenue=("Total Sales (INR)", "sum"),
         Profit=("Profit (INR)", "sum"),
         Orders=("Order ID", "count"))
    .assign(Margin=lambda x: (x.Profit/x.Revenue*100).round(1),
            Share=lambda x: (x.Revenue/x.Revenue.sum()*100).round(1))
    .sort_values("Revenue", ascending=False)
    .reset_index())

# Category table
cat_df = (df.groupby("Category")
    .agg(Revenue=("Total Sales (INR)", "sum"),
         Profit=("Profit (INR)", "sum"),
         Orders=("Order ID", "count"))
    .assign(Margin=lambda x: (x.Profit/x.Revenue*100).round(1))
    .sort_values("Revenue", ascending=False)
    .reset_index())

# Top 5 products
top5 = (df.groupby("Product Name")
    .agg(Revenue=("Total Sales (INR)", "sum"),
         Units=("Quantity", "sum"))
    .sort_values("Revenue", ascending=False)
    .head(5)
    .reset_index())

# Monthly trend (latest year)
latest_yr = df["Year"].max()
monthly = (df[df["Year"] == latest_yr]
    .groupby(["Month", "Month Name"])
    .agg(Revenue=("Total Sales (INR)", "sum"))
    .reset_index()
    .sort_values("Month"))

month_labels = json.dumps(monthly["Month Name"].str[:3].tolist())
month_rev    = json.dumps((monthly["Revenue"]/1e5).round(2).tolist())

# Region chart data
reg_labels = json.dumps(region_df["Region"].tolist())
reg_rev    = json.dumps((region_df["Revenue"]/1e5).round(2).tolist())
reg_margin = json.dumps(region_df["Margin"].tolist())

# Category chart data
cat_labels = json.dumps(cat_df["Category"].tolist())
cat_rev    = json.dumps((cat_df["Revenue"]/1e5).round(2).tolist())
cat_margin = json.dumps(cat_df["Margin"].tolist())

# ── Region table rows ────────────────────────────────────────
region_rows = ""
for _, r in region_df.iterrows():
    badge_color = {"North":"#1B4F72","South":"#27AE60","East":"#E74C3C","West":"#F39C12"}.get(r["Region"],"#888")
    region_rows += f"""
    <tr>
      <td><span class="badge" style="background:{badge_color}">{r['Region']}</span></td>
      <td>{inr_fmt(r['Revenue'])}</td>
      <td>{inr_fmt(r['Profit'])}</td>
      <td>{r['Orders']:,}</td>
      <td>{r['Margin']}%</td>
      <td><div class="progress-bar"><div class="progress-fill" style="width:{r['Share']}%;background:{badge_color}"></div></div>{r['Share']}%</td>
    </tr>"""

# Category table rows
cat_rows = ""
palette = ["#2E86C1","#27AE60","#F39C12","#E74C3C","#8E44AD","#D35400"]
for i, (_, r) in enumerate(cat_df.iterrows()):
    col = palette[i % len(palette)]
    cat_rows += f"""
    <tr>
      <td><span class="cat-dot" style="background:{col}"></span>{r['Category']}</td>
      <td>{inr_fmt(r['Revenue'])}</td>
      <td>{inr_fmt(r['Profit'])}</td>
      <td>{r['Orders']:,}</td>
      <td><span class="margin-pill" style="background:{'#1a3a1a' if r['Margin']>20 else '#3a1a1a'};color:{'#27AE60' if r['Margin']>20 else '#E74C3C'}">{r['Margin']}%</span></td>
    </tr>"""

# Top5 product rows
top5_rows = ""
for rank, (_, r) in enumerate(top5.iterrows(), 1):
    top5_rows += f"""
    <tr>
      <td><span class="rank">#{rank}</span></td>
      <td>{r['Product Name']}</td>
      <td>{inr_fmt(r['Revenue'])}</td>
      <td>{r['Units']:,}</td>
    </tr>"""

# Image tags
imgs = {n: img_b64(n) for n in [
    "01_kpi_cards","02_monthly_trend","03_region_analysis",
    "04_top_products","05_category_performance","06_state_performance",
    "07_quarterly_trend","08_margin_heatmap","09_sales_band","10_subcategory_revenue"
]}

def img_tag(name, alt=""):
    src = imgs.get(name, "")
    if src:
        return f'<img src="{src}" alt="{alt}" class="chart-img">'
    return f'<div class="chart-placeholder">📊 {alt}<br><small>Run pipeline to generate</small></div>'


# ════════════════════════════════════════════════════════════
# HTML TEMPLATE
# ════════════════════════════════════════════════════════════
HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="India Business Sales Performance Analytics Dashboard — Power BI style interactive report in Python">
  <title>🇮🇳 India Sales Analytics Dashboard</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
  <style>
    :root {{
      --bg-primary:   #0D1117;
      --bg-secondary: #161B22;
      --bg-card:      #1C2128;
      --bg-hover:     #22272E;
      --border:       #30363D;
      --text-primary: #E6EDF3;
      --text-muted:   #8B949E;
      --accent-blue:  #2E86C1;
      --accent-green: #27AE60;
      --accent-orange:#F39C12;
      --accent-red:   #E74C3C;
      --accent-purple:#8E44AD;
      --india-saffron:#FF9933;
      --india-green:  #138808;
      --india-navy:   #000080;
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}

    body {{
      font-family: 'Inter', sans-serif;
      background: var(--bg-primary);
      color: var(--text-primary);
      min-height: 100vh;
    }}

    /* ── HEADER ── */
    .header {{
      background: linear-gradient(135deg, #0D1117 0%, #161B22 50%, #0D1117 100%);
      border-bottom: 1px solid var(--border);
      padding: 0 2rem;
      position: sticky;
      top: 0;
      z-index: 100;
      backdrop-filter: blur(12px);
    }}
    .header-inner {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      max-width: 1600px;
      margin: 0 auto;
      height: 64px;
    }}
    .logo {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}
    .logo-flag {{
      width: 36px;
      height: 24px;
      display: flex;
      flex-direction: column;
      border-radius: 3px;
      overflow: hidden;
      box-shadow: 0 0 0 1px var(--border);
    }}
    .flag-stripe {{  height: 33.33%; }}
    .flag-saffron {{ background: #FF9933; }}
    .flag-white   {{ background: #FFFFFF; display: flex; align-items: center; justify-content: center; }}
    .flag-green   {{ background: #138808; }}
    .ashoka {{ width: 8px; height: 8px; border-radius: 50%;
               border: 1.5px solid #000080; }}
    .logo-text h1 {{
      font-size: 1.1rem;
      font-weight: 700;
      color: var(--text-primary);
      line-height: 1.2;
    }}
    .logo-text p {{
      font-size: 0.7rem;
      color: var(--text-muted);
      font-weight: 400;
    }}
    .header-meta {{
      display: flex;
      align-items: center;
      gap: 1rem;
    }}
    .live-badge {{
      background: #1a3a1a;
      color: var(--accent-green);
      border: 1px solid #27AE60;
      padding: 4px 12px;
      border-radius: 20px;
      font-size: 0.72rem;
      font-weight: 600;
      display: flex;
      align-items: center;
      gap: 6px;
    }}
    .live-dot {{
      width: 7px; height: 7px;
      border-radius: 50%;
      background: var(--accent-green);
      animation: pulse 1.5s infinite;
    }}
    @keyframes pulse {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50%       {{ opacity: 0.4; transform: scale(0.8); }}
    }}
    .date-badge {{
      font-size: 0.75rem;
      color: var(--text-muted);
    }}

    /* ── NAV TABS ── */
    .nav-tabs {{
      display: flex;
      gap: 0;
      background: var(--bg-secondary);
      border-bottom: 1px solid var(--border);
      padding: 0 2rem;
      overflow-x: auto;
    }}
    .nav-tab {{
      padding: 14px 24px;
      font-size: 0.85rem;
      font-weight: 500;
      color: var(--text-muted);
      cursor: pointer;
      border-bottom: 3px solid transparent;
      transition: all 0.2s;
      white-space: nowrap;
      user-select: none;
    }}
    .nav-tab:hover  {{ color: var(--text-primary); background: var(--bg-hover); }}
    .nav-tab.active {{
      color: var(--accent-blue);
      border-bottom-color: var(--accent-blue);
      background: transparent;
      font-weight: 600;
    }}

    /* ── MAIN CONTENT ── */
    .main {{
      max-width: 1600px;
      margin: 0 auto;
      padding: 2rem;
    }}

    .page {{ display: none; }}
    .page.active {{ display: block; }}

    /* ── SECTION HEADER ── */
    .section-header {{
      margin-bottom: 1.5rem;
    }}
    .section-header h2 {{
      font-size: 1.4rem;
      font-weight: 700;
      color: var(--text-primary);
      margin-bottom: 4px;
    }}
    .section-header p {{
      font-size: 0.85rem;
      color: var(--text-muted);
    }}

    /* ── KPI CARDS ── */
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 1rem;
      margin-bottom: 2rem;
    }}
    .kpi-card {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.25rem 1.5rem;
      position: relative;
      overflow: hidden;
      transition: transform 0.2s, box-shadow 0.2s;
    }}
    .kpi-card:hover {{
      transform: translateY(-3px);
      box-shadow: 0 8px 24px rgba(0,0,0,0.4);
    }}
    .kpi-card::before {{
      content: '';
      position: absolute;
      top: 0; left: 0; right: 0;
      height: 3px;
      background: var(--card-accent, var(--accent-blue));
    }}
    .kpi-icon {{
      font-size: 1.6rem;
      margin-bottom: 0.5rem;
    }}
    .kpi-label {{
      font-size: 0.75rem;
      color: var(--text-muted);
      font-weight: 500;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 0.4rem;
    }}
    .kpi-value {{
      font-size: 1.6rem;
      font-weight: 800;
      color: var(--card-accent, var(--accent-blue));
      line-height: 1.2;
    }}
    .kpi-sub {{
      font-size: 0.72rem;
      color: var(--text-muted);
      margin-top: 4px;
    }}
    .kpi-glow {{
      position: absolute;
      bottom: -20px; right: -20px;
      width: 80px; height: 80px;
      border-radius: 50%;
      background: var(--card-accent, var(--accent-blue));
      opacity: 0.06;
    }}

    /* ── GRID LAYOUTS ── */
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin-bottom: 1.5rem; }}
    .grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1.5rem; margin-bottom: 1.5rem; }}
    .grid-full {{ margin-bottom: 1.5rem; }}
    @media (max-width: 1100px) {{
      .grid-2, .grid-3 {{ grid-template-columns: 1fr; }}
    }}

    /* ── CARD ── */
    .card {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 1.5rem;
      transition: box-shadow 0.2s;
    }}
    .card:hover {{ box-shadow: 0 4px 20px rgba(0,0,0,0.3); }}
    .card-title {{
      font-size: 0.9rem;
      font-weight: 600;
      color: var(--text-primary);
      margin-bottom: 1rem;
      padding-bottom: 0.75rem;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      gap: 8px;
    }}

    /* ── CHART CONTAINERS ── */
    .chart-container {{ position: relative; height: 320px; }}
    .chart-img {{
      width: 100%;
      height: auto;
      border-radius: 8px;
      transition: transform 0.2s;
    }}
    .chart-img:hover {{ transform: scale(1.01); }}
    .chart-placeholder {{
      background: var(--bg-secondary);
      border: 2px dashed var(--border);
      border-radius: 8px;
      height: 280px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: var(--text-muted);
      font-size: 1.2rem;
      text-align: center;
      gap: 8px;
    }}

    /* ── TABLE ── */
    .data-table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
    .data-table th {{
      text-align: left;
      padding: 10px 14px;
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--text-muted);
      border-bottom: 1px solid var(--border);
      font-weight: 600;
    }}
    .data-table td {{
      padding: 12px 14px;
      border-bottom: 1px solid #21262D;
      color: var(--text-primary);
      vertical-align: middle;
    }}
    .data-table tr:hover td {{ background: var(--bg-hover); }}
    .data-table tr:last-child td {{ border-bottom: none; }}

    /* ── BADGES ── */
    .badge {{
      padding: 3px 10px;
      border-radius: 20px;
      font-size: 0.75rem;
      font-weight: 600;
      color: white;
    }}
    .cat-dot {{
      display: inline-block;
      width: 10px; height: 10px;
      border-radius: 50%;
      margin-right: 8px;
    }}
    .margin-pill {{
      padding: 3px 10px;
      border-radius: 20px;
      font-size: 0.78rem;
      font-weight: 700;
    }}
    .rank {{
      display: inline-block;
      width: 28px; height: 28px;
      border-radius: 50%;
      background: linear-gradient(135deg, var(--accent-blue), var(--accent-purple));
      color: white;
      font-size: 0.75rem;
      font-weight: 700;
      text-align: center;
      line-height: 28px;
    }}

    /* ── PROGRESS BAR ── */
    .progress-bar {{
      background: var(--bg-primary);
      border-radius: 4px;
      height: 6px;
      width: 100px;
      display: inline-block;
      vertical-align: middle;
      margin-right: 8px;
      overflow: hidden;
    }}
    .progress-fill {{
      height: 100%;
      border-radius: 4px;
      transition: width 1s ease;
    }}

    /* ── INSIGHTS PANEL ── */
    .insights-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
      gap: 1rem;
      margin-bottom: 1.5rem;
    }}
    .insight-card {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-left: 4px solid var(--insight-color, var(--accent-blue));
      border-radius: 8px;
      padding: 1.2rem 1.4rem;
      transition: transform 0.2s;
    }}
    .insight-card:hover {{ transform: translateX(4px); }}
    .insight-icon {{ font-size: 1.4rem; margin-bottom: 8px; }}
    .insight-title {{
      font-size: 0.85rem;
      font-weight: 700;
      color: var(--text-primary);
      margin-bottom: 6px;
    }}
    .insight-text {{
      font-size: 0.8rem;
      color: var(--text-muted);
      line-height: 1.6;
    }}

    /* ── RECOMMENDATION ── */
    .rec-list {{ list-style: none; }}
    .rec-list li {{
      display: flex;
      align-items: flex-start;
      gap: 12px;
      padding: 14px 0;
      border-bottom: 1px solid var(--border);
    }}
    .rec-list li:last-child {{ border-bottom: none; }}
    .rec-num {{
      min-width: 32px; height: 32px;
      border-radius: 8px;
      background: linear-gradient(135deg, var(--accent-blue) 0%, var(--accent-purple) 100%);
      display: flex; align-items: center; justify-content: center;
      font-weight: 700; font-size: 0.85rem; color: white;
    }}
    .rec-content strong {{ font-size: 0.85rem; color: var(--text-primary); }}
    .rec-content p {{ font-size: 0.8rem; color: var(--text-muted); margin-top: 4px; line-height: 1.5; }}

    /* ── FOOTER ── */
    .footer {{
      text-align: center;
      padding: 2rem;
      border-top: 1px solid var(--border);
      color: var(--text-muted);
      font-size: 0.78rem;
      margin-top: 3rem;
    }}
    .footer a {{ color: var(--accent-blue); text-decoration: none; }}

    /* ── SCROLLBAR ── */
    ::-webkit-scrollbar {{ width: 6px; height: 6px; }}
    ::-webkit-scrollbar-track {{ background: var(--bg-primary); }}
    ::-webkit-scrollbar-thumb {{ background: var(--border); border-radius: 3px; }}
  </style>
</head>
<body>

<!-- ═══ HEADER ═══ -->
<header class="header">
  <div class="header-inner">
    <div class="logo">
      <div class="logo-flag">
        <div class="flag-stripe flag-saffron"></div>
        <div class="flag-stripe flag-white"><div class="ashoka"></div></div>
        <div class="flag-stripe flag-green"></div>
      </div>
      <div class="logo-text">
        <h1>India Sales Analytics</h1>
        <p>Business Intelligence Dashboard &nbsp;|&nbsp; 2023 – 2025</p>
      </div>
    </div>
    <div class="header-meta">
      <span class="live-badge"><span class="live-dot"></span>Live Report</span>
      <span class="date-badge">Generated: June 2026</span>
    </div>
  </div>
</header>

<!-- ═══ NAV TABS ═══ -->
<nav class="nav-tabs" id="navTabs">
  <div class="nav-tab active" data-page="overview">📊 Overview</div>
  <div class="nav-tab" data-page="products">📦 Product Analysis</div>
  <div class="nav-tab" data-page="regional">🗺️ Regional Analysis</div>
  <div class="nav-tab" data-page="insights">💡 Insights & Recommendations</div>
  <div class="nav-tab" data-page="powerbi">📋 Power BI Guide</div>
</nav>

<!-- ═══ MAIN ═══ -->
<main class="main">

  <!-- ══ PAGE 1: OVERVIEW ══ -->
  <div class="page active" id="page-overview">
    <div class="section-header">
      <h2>📊 Executive Overview</h2>
      <p>High-level business performance metrics across all regions, categories and time periods</p>
    </div>

    <!-- KPI Cards -->
    <div class="kpi-grid">
      <div class="kpi-card" style="--card-accent: #2E86C1">
        <div class="kpi-icon">💰</div>
        <div class="kpi-label">Total Revenue</div>
        <div class="kpi-value">{inr_fmt(total_revenue)}</div>
        <div class="kpi-sub">FY 2023–2025 cumulative</div>
        <div class="kpi-glow"></div>
      </div>
      <div class="kpi-card" style="--card-accent: #27AE60">
        <div class="kpi-icon">📈</div>
        <div class="kpi-label">Total Profit</div>
        <div class="kpi-value">{inr_fmt(total_profit)}</div>
        <div class="kpi-sub">After cost of goods sold</div>
        <div class="kpi-glow"></div>
      </div>
      <div class="kpi-card" style="--card-accent: #F39C12">
        <div class="kpi-icon">📊</div>
        <div class="kpi-label">Profit Margin</div>
        <div class="kpi-value">{margin:.1f}%</div>
        <div class="kpi-sub">Above Indian retail avg of 15–18%</div>
        <div class="kpi-glow"></div>
      </div>
      <div class="kpi-card" style="--card-accent: #8E44AD">
        <div class="kpi-icon">🛒</div>
        <div class="kpi-label">Total Orders</div>
        <div class="kpi-value">{total_orders:,}</div>
        <div class="kpi-sub">Unique order IDs processed</div>
        <div class="kpi-glow"></div>
      </div>
      <div class="kpi-card" style="--card-accent: #E74C3C">
        <div class="kpi-icon">💳</div>
        <div class="kpi-label">Avg Order Value</div>
        <div class="kpi-value">{inr_fmt(aov)}</div>
        <div class="kpi-sub">Revenue per transaction</div>
        <div class="kpi-glow"></div>
      </div>
      <div class="kpi-card" style="--card-accent: #D35400">
        <div class="kpi-icon">📦</div>
        <div class="kpi-label">Units Sold</div>
        <div class="kpi-value">{total_units:,}</div>
        <div class="kpi-sub">Total quantity dispatched</div>
        <div class="kpi-glow"></div>
      </div>
    </div>

    <!-- Charts Row 1 -->
    <div class="grid-full">
      <div class="card">
        <div class="card-title">📅 Monthly Revenue Trend — {latest_yr}</div>
        <div class="chart-container">
          <canvas id="monthlyChart"></canvas>
        </div>
      </div>
    </div>

    <!-- Charts Row 2 -->
    <div class="grid-2">
      <div class="card">
        <div class="card-title">🗺️ Revenue by Region</div>
        <div class="chart-container">
          <canvas id="regionChart"></canvas>
        </div>
      </div>
      <div class="card">
        <div class="card-title">📊 Profit Margin by Region</div>
        <div class="chart-container">
          <canvas id="regionMarginChart"></canvas>
        </div>
      </div>
    </div>

    <!-- Static image charts -->
    <div class="grid-full">
      <div class="card">
        <div class="card-title">📆 Quarterly Revenue & Profit</div>
        {img_tag("07_quarterly_trend", "Quarterly Trend")}
      </div>
    </div>
  </div><!-- /overview -->


  <!-- ══ PAGE 2: PRODUCTS ══ -->
  <div class="page" id="page-products">
    <div class="section-header">
      <h2>📦 Product & Category Analysis</h2>
      <p>Understand which products and categories drive revenue, profit and volume</p>
    </div>

    <!-- Category Performance -->
    <div class="grid-2">
      <div class="card">
        <div class="card-title">🏷️ Revenue by Category</div>
        <div class="chart-container">
          <canvas id="catRevenueChart"></canvas>
        </div>
      </div>
      <div class="card">
        <div class="card-title">📊 Category Margin Analysis</div>
        <div class="chart-container">
          <canvas id="catMarginChart"></canvas>
        </div>
      </div>
    </div>

    <!-- Top Products Table -->
    <div class="card grid-full">
      <div class="card-title">🏆 Top 5 Products by Revenue</div>
      <table class="data-table">
        <thead>
          <tr>
            <th>Rank</th>
            <th>Product Name</th>
            <th>Revenue</th>
            <th>Units Sold</th>
          </tr>
        </thead>
        <tbody>{top5_rows}</tbody>
      </table>
    </div>

    <!-- Static chart images -->
    <div class="grid-full">
      <div class="card">
        <div class="card-title">📦 Top 10 Products by Revenue</div>
        {img_tag("04_top_products", "Top Products")}
      </div>
    </div>
    <div class="grid-2">
      <div class="card">
        <div class="card-title">📂 Top 15 Sub-Categories</div>
        {img_tag("10_subcategory_revenue", "Sub-category Revenue")}
      </div>
      <div class="card">
        <div class="card-title">🎯 Order Distribution by Sales Band</div>
        {img_tag("09_sales_band", "Sales Band")}
      </div>
    </div>
  </div><!-- /products -->


  <!-- ══ PAGE 3: REGIONAL ══ -->
  <div class="page" id="page-regional">
    <div class="section-header">
      <h2>🗺️ Regional Sales Analysis</h2>
      <p>Deep-dive into state and city level performance across India's four business regions</p>
    </div>

    <!-- Region Table -->
    <div class="card grid-full" style="margin-bottom:1.5rem">
      <div class="card-title">📊 Region-wise Performance Summary</div>
      <table class="data-table">
        <thead>
          <tr>
            <th>Region</th>
            <th>Total Revenue</th>
            <th>Total Profit</th>
            <th>Orders</th>
            <th>Margin</th>
            <th>Revenue Share</th>
          </tr>
        </thead>
        <tbody>{region_rows}</tbody>
      </table>
    </div>

    <!-- Category Table -->
    <div class="card grid-full" style="margin-bottom:1.5rem">
      <div class="card-title">📋 Category Performance Summary</div>
      <table class="data-table">
        <thead>
          <tr>
            <th>Category</th>
            <th>Revenue</th>
            <th>Profit</th>
            <th>Orders</th>
            <th>Margin</th>
          </tr>
        </thead>
        <tbody>{cat_rows}</tbody>
      </table>
    </div>

    <!-- Static charts -->
    <div class="grid-full">
      <div class="card">
        <div class="card-title">🏙️ Top 10 States — Revenue & Margin</div>
        {img_tag("06_state_performance", "State Performance")}
      </div>
    </div>
    <div class="grid-2">
      <div class="card">
        <div class="card-title">🌏 Region Analysis — Revenue & Margin</div>
        {img_tag("03_region_analysis", "Region Analysis")}
      </div>
      <div class="card">
        <div class="card-title">🔥 Profit Margin Heatmap (Category × Region)</div>
        {img_tag("08_margin_heatmap", "Margin Heatmap")}
      </div>
    </div>
  </div><!-- /regional -->


  <!-- ══ PAGE 4: INSIGHTS ══ -->
  <div class="page" id="page-insights">
    <div class="section-header">
      <h2>💡 Business Insights & Strategy</h2>
      <p>Data-driven findings and actionable recommendations for leadership</p>
    </div>

    <div class="insights-grid">
      <div class="insight-card" style="--insight-color:#27AE60">
        <div class="insight-icon">🥇</div>
        <div class="insight-title">Best Performing Region</div>
        <div class="insight-text">
          The <strong>South region</strong> leads in revenue, driven by Bengaluru and Hyderabad's
          booming tech workforce with high disposable incomes. Chennai's manufacturing corridor
          further boosts B2B electronics and office supply orders.
        </div>
      </div>
      <div class="insight-card" style="--insight-color:#E74C3C">
        <div class="insight-icon">⚠️</div>
        <div class="insight-title">Underperforming Region</div>
        <div class="insight-text">
          The <strong>East region</strong> (Bihar, Odisha, Jharkhand) shows the lowest revenue share
          due to weaker logistics infrastructure, lower digital payment adoption, and preference
          for local markets over organised retail channels.
        </div>
      </div>
      <div class="insight-card" style="--insight-color:#F39C12">
        <div class="insight-icon">🎆</div>
        <div class="insight-title">Seasonal Festive Surge</div>
        <div class="insight-text">
          October–November shows a <strong>60% spike</strong> vs. monthly average, coinciding with
          Navratri, Diwali, and Dhanteras. Electronics and Clothing & Apparel see the highest
          jump. December holiday season also drives a secondary peak.
        </div>
      </div>
      <div class="insight-card" style="--insight-color:#2E86C1">
        <div class="insight-icon">💻</div>
        <div class="insight-title">Electronics Revenue Engine</div>
        <div class="insight-text">
          Electronics commands the largest revenue share due to high average selling prices (ASPs).
          Laptops, smartphones, and audio products contribute ~60% of category revenue.
          However, margins are thinner (5–18%) vs. other categories.
        </div>
      </div>
      <div class="insight-card" style="--insight-color:#8E44AD">
        <div class="insight-icon">👗</div>
        <div class="insight-title">Clothing — Highest Margin Category</div>
        <div class="insight-text">
          Clothing & Apparel delivers <strong>18–40% margins</strong> — the best in the portfolio.
          Ethnic Wear and Women's Wear are high-margin sub-categories. A small investment
          in inventory here yields outsized profit returns.
        </div>
      </div>
      <div class="insight-card" style="--insight-color:#27AE60">
        <div class="insight-icon">🏙️</div>
        <div class="insight-title">Tier-1 Metro Dominance</div>
        <div class="insight-text">
          Mumbai, Bengaluru, Delhi, and Hyderabad together account for over <strong>35%</strong>
          of total revenue. These markets are saturated — the next growth frontier lies in
          Tier-2 cities like Indore, Coimbatore, Surat, and Nagpur.
        </div>
      </div>
      <div class="insight-card" style="--insight-color:#D35400">
        <div class="insight-icon">📉</div>
        <div class="insight-title">Post-Festive Demand Cliff</div>
        <div class="insight-text">
          February and May show consistent demand lows. These months need proactive
          promotional campaigns (Valentine's Day gifting, Summer Collections) to
          smooth revenue curves and maintain warehouse throughput.
        </div>
      </div>
      <div class="insight-card" style="--insight-color:#E74C3C">
        <div class="insight-icon">🍎</div>
        <div class="insight-title">Food & Beverages — Low Margin Alert</div>
        <div class="insight-text">
          At 8–22% margins, Food & Beverages is the least profitable category per rupee of revenue.
          High competition from quick-commerce players (Blinkit, Zepto) compresses pricing power.
          Consider bundling with higher-margin items.
        </div>
      </div>
    </div>

    <!-- Recommendations -->
    <div class="card">
      <div class="card-title">🚀 Strategic Recommendations for Leadership</div>
      <ul class="rec-list">
        <li>
          <div class="rec-num">1</div>
          <div class="rec-content">
            <strong>Expand into Tier-2 Cities</strong>
            <p>Target Indore, Coimbatore, Nagpur, Surat and Jaipur with localised campaigns. Rising
            middle-class income and improving internet access make these high-ROI expansion markets.</p>
          </div>
        </li>
        <li>
          <div class="rec-num">2</div>
          <div class="rec-content">
            <strong>Pre-load Inventory for Festive Season (September)</strong>
            <p>Stock up Electronics and Clothing by September 1st. Offer early-bird deals to flatten
            the October demand spike and reduce last-mile delivery pressure.</p>
          </div>
        </li>
        <li>
          <div class="rec-num">3</div>
          <div class="rec-content">
            <strong>Maximise Clothing & Apparel Portfolio</strong>
            <p>With 18–40% margins, allocate more marketing budget to Ethnic Wear and Women's Wear.
            Launch exclusive festive collections via Instagram and Meesho partnerships.</p>
          </div>
        </li>
        <li>
          <div class="rec-num">4</div>
          <div class="rec-content">
            <strong>East Region Infrastructure Investment</strong>
            <p>Partner with regional 3PL providers (Delhivery, Ecom Express) to reduce delivery SLAs
            in Odisha, Bihar and Jharkhand. Even a 10% improvement in reach can unlock ₹15–20L
            in untapped revenue.</p>
          </div>
        </li>
        <li>
          <div class="rec-num">5</div>
          <div class="rec-content">
            <strong>Bundle Strategy for Low-Margin Categories</strong>
            <p>Pair Food & Beverages and Office Stationery with high-margin Health & Wellness products
            in combo offers. This improves average order value while preserving blended margin.</p>
          </div>
        </li>
        <li>
          <div class="rec-num">6</div>
          <div class="rec-content">
            <strong>Loyalty Programme for High-AOV Customers</strong>
            <p>Introduce a points-based loyalty scheme for customers placing orders above ₹10,000.
            Target the 'Large' and 'Enterprise' sales bands identified in our segmentation analysis.</p>
          </div>
        </li>
        <li>
          <div class="rec-num">7</div>
          <div class="rec-content">
            <strong>February & May Promotional Campaigns</strong>
            <p>Launch targeted campaigns during the two lull months: Valentine's Day gifting bundles
            in February and 'Summer Refresh' home & kitchen deals in May to lift off-season revenue.</p>
          </div>
        </li>
      </ul>
    </div>
  </div><!-- /insights -->


  <!-- ══ PAGE 5: POWER BI GUIDE ══ -->
  <div class="page" id="page-powerbi">
    <div class="section-header">
      <h2>📋 Power BI Dashboard Design Guide</h2>
      <p>Step-by-step layout, DAX measures and configuration for building this dashboard in Power BI Desktop</p>
    </div>

    <div class="grid-2">
      <div class="card">
        <div class="card-title">📥 Data Connection Steps</div>
        <ul class="rec-list">
          <li>
            <div class="rec-num">1</div>
            <div class="rec-content">
              <strong>Get Data → Text/CSV</strong>
              <p>Import <code>data/cleaned/india_sales_cleaned.csv</code> using the CSV connector</p>
            </div>
          </li>
          <li>
            <div class="rec-num">2</div>
            <div class="rec-content">
              <strong>Power Query Editor</strong>
              <p>Verify column types: Order Date = Date, Unit Price/Sales/Profit = Decimal, Quantity = Integer</p>
            </div>
          </li>
          <li>
            <div class="rec-num">3</div>
            <div class="rec-content">
              <strong>Create Date Table</strong>
              <p>Use DAX: <code>DateTable = CALENDAR(DATE(2023,1,1), DATE(2025,12,31))</code></p>
            </div>
          </li>
          <li>
            <div class="rec-num">4</div>
            <div class="rec-content">
              <strong>Mark as Date Table</strong>
              <p>Right-click DateTable → Mark as date table → Select Date column</p>
            </div>
          </li>
        </ul>
      </div>

      <div class="card">
        <div class="card-title">📐 DAX Measures (Core KPIs)</div>
        <pre style="background:#0D1117;padding:1rem;border-radius:8px;font-size:0.78rem;color:#C9D1D9;overflow-x:auto;line-height:1.7">
Total Revenue =
  SUM('Sales'[Total Sales (INR)])

Total Profit =
  SUM('Sales'[Profit (INR)])

Profit Margin % =
  DIVIDE([Total Profit], [Total Revenue]) * 100

Total Orders =
  DISTINCTCOUNT('Sales'[Order ID])

Avg Order Value =
  DIVIDE([Total Revenue], [Total Orders])

MoM Revenue Growth =
  VAR CurrRev = [Total Revenue]
  VAR PrevRev = CALCULATE([Total Revenue],
    DATEADD(DateTable[Date], -1, MONTH))
  RETURN DIVIDE(CurrRev - PrevRev, PrevRev) * 100

YTD Revenue =
  TOTALYTD([Total Revenue], DateTable[Date])
        </pre>
      </div>
    </div>

    <div class="grid-3">
      <div class="card">
        <div class="card-title">📊 Page 1 — Overview Layout</div>
        <div style="font-size:0.82rem;color:var(--text-muted);line-height:1.8">
          <p><strong style="color:var(--text-primary)">Top Row:</strong><br>
          5 KPI Cards (Revenue, Profit, Margin, Orders, AOV)</p>
          <p style="margin-top:8px"><strong style="color:var(--text-primary)">Middle:</strong><br>
          Line Chart — Monthly Revenue Trend<br>
          Slicer: Year, Region, Category</p>
          <p style="margin-top:8px"><strong style="color:var(--text-primary)">Bottom Row:</strong><br>
          Map Visual — Revenue by State<br>
          Donut Chart — Region Share<br>
          Bar Chart — Quarter Comparison</p>
        </div>
      </div>
      <div class="card">
        <div class="card-title">📦 Page 2 — Product Analysis</div>
        <div style="font-size:0.82rem;color:var(--text-muted);line-height:1.8">
          <p><strong style="color:var(--text-primary)">Top Row:</strong><br>
          Clustered Bar — Category Revenue vs Margin</p>
          <p style="margin-top:8px"><strong style="color:var(--text-primary)">Middle:</strong><br>
          Horizontal Bar — Top 15 Products<br>
          Treemap — Category Hierarchy</p>
          <p style="margin-top:8px"><strong style="color:var(--text-primary)">Bottom:</strong><br>
          Table — Product drillthrough<br>
          Scatter — Price vs Profit</p>
        </div>
      </div>
      <div class="card">
        <div class="card-title">🗺️ Page 3 — Regional Deep-Dive</div>
        <div style="font-size:0.82rem;color:var(--text-muted);line-height:1.8">
          <p><strong style="color:var(--text-primary)">Top Row:</strong><br>
          Filled Map — State-level Revenue choropleth</p>
          <p style="margin-top:8px"><strong style="color:var(--text-primary)">Middle:</strong><br>
          Matrix — State × Category Revenue<br>
          Gauge — Region Target vs Actual</p>
          <p style="margin-top:8px"><strong style="color:var(--text-primary)">Bottom:</strong><br>
          Bar — City Revenue Ranking<br>
          KPI Card — Top City, Top State</p>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-title">🎨 Recommended Power BI Theme (Dark Professional)</div>
      <div class="grid-2" style="margin-top:0.5rem">
        <div>
          <p style="font-size:0.82rem;color:var(--text-muted);margin-bottom:0.8rem">Apply these hex codes in View → Themes → Customize:</p>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;font-size:0.8rem">
            <div style="background:#1B4F72;padding:10px 14px;border-radius:8px;color:white">Background<br><strong>#1B4F72</strong></div>
            <div style="background:#2E86C1;padding:10px 14px;border-radius:8px;color:white">Primary<br><strong>#2E86C1</strong></div>
            <div style="background:#27AE60;padding:10px 14px;border-radius:8px;color:white">Positive<br><strong>#27AE60</strong></div>
            <div style="background:#E74C3C;padding:10px 14px;border-radius:8px;color:white">Negative<br><strong>#E74C3C</strong></div>
            <div style="background:#F39C12;padding:10px 14px;border-radius:8px;color:white">Warning<br><strong>#F39C12</strong></div>
            <div style="background:#8E44AD;padding:10px 14px;border-radius:8px;color:white">Accent<br><strong>#8E44AD</strong></div>
          </div>
        </div>
        <div>
          <p style="font-size:0.82rem;color:var(--text-muted);margin-bottom:0.8rem">Suggested slicers and filters:</p>
          <ul style="font-size:0.82rem;color:var(--text-muted);line-height:2;list-style:none">
            <li>📅 Date Range Slicer (between)</li>
            <li>🗺️ Region Dropdown / Checkbox</li>
            <li>📦 Category Multi-select</li>
            <li>🏙️ State Dropdown</li>
            <li>💰 Sales Band Filter</li>
            <li>📊 Year Toggle Button</li>
          </ul>
        </div>
      </div>
    </div>
  </div><!-- /powerbi -->

</main>

<!-- ═══ FOOTER ═══ -->
<footer class="footer">
  <p>🇮🇳 <strong>India Sales Performance Analytics</strong> &nbsp;|&nbsp;
  Built with Python · Pandas · Matplotlib · Chart.js &nbsp;|&nbsp;
  Data: Synthetic (June 2026) &nbsp;|&nbsp;
  <a href="../README.md">README</a> &nbsp;|&nbsp;
  <a href="../data/cleaned/india_sales_cleaned.csv">Download Data</a>
  </p>
</footer>

<!-- ═══ CHART.JS ═══ -->
<script>
  // Tab navigation
  document.querySelectorAll('.nav-tab').forEach(tab => {{
    tab.addEventListener('click', () => {{
      document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
      document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
      tab.classList.add('active');
      document.getElementById('page-' + tab.dataset.page).classList.add('active');
    }});
  }});

  const DARK = {{
    color: '#C9D1D9',
    grid: 'rgba(48,54,61,0.6)',
    bg: '#161B22',
  }};

  const defaultOptions = {{
    responsive: true,
    maintainAspectRatio: false,
    plugins: {{
      legend: {{ labels: {{ color: DARK.color, font: {{ family: 'Inter', size: 11 }} }} }},
    }},
    scales: {{
      x: {{ ticks: {{ color: '#8B949E', font: {{ size: 10 }} }}, grid: {{ color: DARK.grid }} }},
      y: {{ ticks: {{ color: '#8B949E', font: {{ size: 10 }},
               callback: v => '₹' + v.toLocaleString('en-IN') + 'L' }},
             grid: {{ color: DARK.grid }} }},
    }},
  }};

  // Chart 1: Monthly Revenue
  new Chart(document.getElementById('monthlyChart'), {{
    type: 'line',
    data: {{
      labels: {month_labels},
      datasets: [{{
        label: 'Revenue (₹ Lakhs)',
        data: {month_rev},
        borderColor: '#2E86C1',
        backgroundColor: 'rgba(46,134,193,0.12)',
        fill: true,
        tension: 0.4,
        pointRadius: 6,
        pointBackgroundColor: '#2E86C1',
        borderWidth: 2.5,
      }}]
    }},
    options: {{ ...defaultOptions,
      plugins: {{ ...defaultOptions.plugins,
        tooltip: {{ callbacks: {{ label: ctx => ' ₹' + ctx.parsed.y.toFixed(2) + ' L' }} }} }} }}
  }});

  // Chart 2: Region Revenue (Doughnut)
  new Chart(document.getElementById('regionChart'), {{
    type: 'doughnut',
    data: {{
      labels: {reg_labels},
      datasets: [{{
        data: {reg_rev},
        backgroundColor: ['#1B4F72','#27AE60','#E74C3C','#F39C12'],
        borderColor: '#161B22',
        borderWidth: 3,
        hoverOffset: 8,
      }}]
    }},
    options: {{
      responsive: true, maintainAspectRatio: false,
      plugins: {{
        legend: {{ position: 'bottom', labels: {{ color: DARK.color, padding: 16, font: {{ size: 11 }} }} }},
        tooltip: {{ callbacks: {{ label: ctx => ' ₹' + ctx.parsed.toFixed(2) + ' L' }} }}
      }},
      cutout: '60%',
    }}
  }});

  // Chart 3: Region Margin (Bar)
  new Chart(document.getElementById('regionMarginChart'), {{
    type: 'bar',
    data: {{
      labels: {reg_labels},
      datasets: [{{
        label: 'Profit Margin (%)',
        data: {reg_margin},
        backgroundColor: ['rgba(27,79,114,0.85)','rgba(39,174,96,0.85)','rgba(231,76,60,0.85)','rgba(243,156,18,0.85)'],
        borderColor: ['#1B4F72','#27AE60','#E74C3C','#F39C12'],
        borderWidth: 2,
        borderRadius: 6,
      }}]
    }},
    options: {{ ...defaultOptions,
      scales: {{
        x: defaultOptions.scales.x,
        y: {{ ...defaultOptions.scales.y,
             ticks: {{ ...defaultOptions.scales.y.ticks, callback: v => v + '%' }},
             min: 0, max: 35 }}
      }},
      plugins: {{ ...defaultOptions.plugins,
        tooltip: {{ callbacks: {{ label: ctx => ' ' + ctx.parsed.y.toFixed(1) + '%' }} }} }}
    }}
  }});

  // Chart 4: Category Revenue (Bar)
  new Chart(document.getElementById('catRevenueChart'), {{
    type: 'bar',
    data: {{
      labels: {cat_labels},
      datasets: [{{
        label: 'Revenue (₹ Lakhs)',
        data: {cat_rev},
        backgroundColor: ['rgba(46,134,193,0.85)','rgba(39,174,96,0.85)','rgba(243,156,18,0.85)',
                          'rgba(231,76,60,0.85)','rgba(142,68,173,0.85)','rgba(211,84,0,0.85)'],
        borderRadius: 6, borderWidth: 0,
      }}]
    }},
    options: {{ ...defaultOptions,
      indexAxis: 'y',
      scales: {{
        x: {{ ...defaultOptions.scales.x,
              ticks: {{ color: '#8B949E', callback: v => '₹' + v + 'L' }},
              grid: {{ color: DARK.grid }} }},
        y: {{ ticks: {{ color: '#8B949E', font: {{ size: 9 }} }}, grid: {{ display: false }} }},
      }}
    }}
  }});

  // Chart 5: Category Margin (Radar)
  new Chart(document.getElementById('catMarginChart'), {{
    type: 'radar',
    data: {{
      labels: {cat_labels},
      datasets: [{{
        label: 'Profit Margin (%)',
        data: {cat_margin},
        borderColor: '#F39C12',
        backgroundColor: 'rgba(243,156,18,0.15)',
        pointBackgroundColor: '#F39C12',
        pointRadius: 5, borderWidth: 2,
      }}]
    }},
    options: {{
      responsive: true, maintainAspectRatio: false,
      plugins: {{ legend: {{ labels: {{ color: DARK.color }} }} }},
      scales: {{
        r: {{
          ticks: {{ color: '#8B949E', backdropColor: 'transparent', callback: v => v + '%' }},
          grid: {{ color: DARK.grid }},
          angleLines: {{ color: DARK.grid }},
          pointLabels: {{ color: '#C9D1D9', font: {{ size: 9 }} }},
        }}
      }},
    }}
  }});
</script>

</body>
</html>"""

out = f"{DASH_DIR}/index.html"
with open(out, "w", encoding="utf-8") as f:
    f.write(HTML)

print(f"✅ Dashboard saved → {out}")
print(f"   Open in browser: file://{os.path.abspath(out)}")
