# 🇮🇳 India Business Sales Performance Analytics

<div align="center">

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?style=for-the-badge&logo=pandas&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.8-orange?style=for-the-badge)
![Power BI](https://img.shields.io/badge/Power_BI-Compatible-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

**A complete, end-to-end Data Science & Business Intelligence project**  
**focused on Indian retail sales analytics — built with Python and Pandas**

[📊 View Dashboard](#-dashboard) · [📁 Project Structure](#-project-structure) · [🚀 Quick Start](#-quick-start) · [💡 Key Insights](#-key-insights)

---

</div>

## 📌 Project Overview

This project delivers a **full-cycle Business Intelligence solution** for an Indian retail business operating across North, South, East, and West India. It covers:

| Phase | Description |
|-------|-------------|
| 📊 **Data Generation** | Synthetic but realistic Indian sales data (600 orders, 2023–2025) |
| 🧹 **Data Cleaning** | Missing value imputation, deduplication, type enforcement |
| 📈 **KPI Analysis** | Revenue, Profit, Margins, Regional, Product, Seasonal trends |
| 📉 **Visualizations** | 10 professional dark-themed charts (Matplotlib + Seaborn) |
| 🌐 **Dashboard** | Self-contained interactive HTML dashboard (Chart.js) |
| 📋 **Power BI Guide** | Layout, DAX measures, and theme configuration |
| 💡 **Insights** | Data-backed business findings and actionable recommendations |

---

## 📁 Project Structure

```
india-sales-analytics/
│
├── 📂 data/
│   ├── generate_dataset.py        ← Synthetic data generator
│   ├── raw/
│   │   └── india_sales_raw.csv    ← Raw dataset (600 rows, with intentional nulls)
│   └── cleaned/
│       └── india_sales_cleaned.csv← Cleaned & enriched dataset (17 columns)
│
├── 📂 notebooks/
│   ├── 01_data_cleaning.py        ← Full cleaning pipeline with logging
│   ├── 02_kpi_analysis.py         ← KPI computation, insights, recommendations
│   └── 03_visualizations.py       ← 10 professional charts → images/
│
├── 📂 dashboard/
│   ├── generate_dashboard.py      ← Builds interactive HTML dashboard
│   └── index.html                 ← 🌐 Self-contained dashboard (open in browser)
│
├── 📂 reports/
│   ├── kpi_region.csv             ← Region-wise KPI summary
│   ├── kpi_category.csv           ← Category performance
│   ├── kpi_top_products.csv       ← Top 15 products by revenue
│   ├── kpi_monthly_trend.csv      ← Monthly revenue trend
│   ├── kpi_quarterly.csv          ← Quarterly breakdown
│   └── kpi_state.csv              ← State-level analysis
│
├── 📂 images/
│   ├── 01_kpi_cards.png           ← KPI summary card visual
│   ├── 02_monthly_trend.png       ← Monthly revenue line chart
│   ├── 03_region_analysis.png     ← Region donut + margin bar
│   ├── 04_top_products.png        ← Top 10 products horizontal bar
│   ├── 05_category_performance.png← Category revenue vs margin dual-axis
│   ├── 06_state_performance.png   ← Top 10 states bar + margin line
│   ├── 07_quarterly_trend.png     ← QoQ revenue & profit
│   ├── 08_margin_heatmap.png      ← Category × Region margin heatmap
│   ├── 09_sales_band.png          ← Order sales band pie chart
│   └── 10_subcategory_revenue.png ← Top 15 sub-categories bar
│
├── run_pipeline.py                ← 🚀 ONE-CLICK full pipeline runner
├── requirements.txt               ← Python dependencies
└── README.md                      ← This file
```

---

## 📊 Dataset Description

**File:** `data/cleaned/india_sales_cleaned.csv`  
**Rows:** 600 orders | **Columns:** 17 | **Period:** Jan 2023 – Dec 2025

| Column | Type | Description |
|--------|------|-------------|
| Order ID | String | Unique order identifier (e.g., `ORD-42891`) |
| Order Date | Date | Order placement date (DD-MM-YYYY) |
| Product Name | String | Full product name |
| Category | String | 6 categories (Electronics, Clothing, etc.) |
| Sub-Category | String | 26 sub-categories |
| City | String | Indian city (40+ cities) |
| State | String | Indian state (20 states) |
| Region | String | North / South / East / West |
| Quantity | Integer | Units ordered (1–10) |
| Unit Price (INR) | Float | Price per unit in ₹ |
| Total Sales (INR) | Float | Quantity × Unit Price |
| Profit (INR) | Float | Revenue × Margin |
| **Profit Margin (%)** | Float | _Derived_ |
| **Year / Month / Quarter** | Int/Str | _Derived_ |
| **Day of Week** | String | _Derived_ |
| **Revenue per Unit** | Float | _Derived_ |
| **Sales Band** | Category | Small / Medium / Large / Enterprise |

### Categories & Pricing

| Category | Sub-categories | Price Range (₹) | Margin |
|----------|---------------|-----------------|--------|
| Electronics | Mobile, Laptops, Audio, Cameras, Smart Home | 499 – 61,999 | 5–18% |
| Clothing & Apparel | Men's, Women's, Kids, Footwear, Ethnic | 99 – 12,999 | 18–40% |
| Home & Kitchen | Appliances, Furniture, Décor, Cleaning | 349 – 45,999 | 12–30% |
| Health & Wellness | Fitness, Personal Care, Nutrition, Ayurveda | 149 – 29,999 | 20–45% |
| Office & Stationery | Supplies, Equipment, Stationery | 99 – 14,999 | 15–35% |
| Food & Beverages | Packaged Foods, Beverages, Snacks | 89 – 599 | 8–22% |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/india-sales-analytics.git
cd india-sales-analytics

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the complete pipeline (one command!)
python run_pipeline.py
```

### Run Individual Steps

```bash
# Step 1: Generate raw dataset
python data/generate_dataset.py

# Step 2: Clean & preprocess
python notebooks/01_data_cleaning.py

# Step 3: KPI analysis & business insights
python notebooks/02_kpi_analysis.py

# Step 4: Generate all 10 charts
python notebooks/03_visualizations.py

# Step 5: Build interactive HTML dashboard
python dashboard/generate_dashboard.py
```

### View Dashboard

```bash
# Open the dashboard in your browser
start dashboard/index.html        # Windows
open  dashboard/index.html        # macOS
xdg-open dashboard/index.html     # Linux
```

---

## 📈 Key Business KPIs

| KPI | Value | Benchmark |
|-----|-------|-----------|
| 💰 Total Revenue | ₹XX.XX Cr | — |
| 📈 Total Profit | ₹XX.XX L | — |
| 📊 Profit Margin | XX.X% | Indian retail avg: 15–18% |
| 🛒 Total Orders | 600 | — |
| 💳 Avg Order Value | ₹X,XXX | — |

> _Run the pipeline to compute actual values from your generated dataset_

---

## 💡 Key Insights

### 🥇 Top Performing Region
- **South India** leads in revenue (Bengaluru, Hyderabad, Chennai drive Tier-1 demand)
- High tech-workforce density → premium electronics adoption

### 🎆 Seasonal Peaks
- **October–November**: Diwali / Dhanteras festive surge (+60% vs. monthly avg)
- **December**: Christmas + year-end corporate gifting
- **January**: Republic Day sale + new-year fitness purchases

### 📦 Best Category by Profit
- **Clothing & Apparel**: 18–40% margins, best profitability per ₹ of revenue
- **Health & Wellness**: 20–45% margins, fastest growing category

### ⚠️ Underperforming Areas
- **East Region** (Bihar, Odisha, Jharkhand): Lowest revenue share, logistics gaps
- **Food & Beverages**: Thin 8–22% margins, high competition from quick-commerce

---

## 📊 Dashboard Pages

| Page | Contents |
|------|----------|
| **📊 Overview** | KPI Cards, Monthly Trend, Region Donut, Quarterly Chart |
| **📦 Product Analysis** | Category Revenue/Margin, Top 5 Table, Sub-category & Sales Band |
| **🗺️ Regional Analysis** | Region & Category Tables, State Performance, Heatmap |
| **💡 Insights** | 8 Business Insights, 7 Strategic Recommendations |
| **📋 Power BI Guide** | DAX Measures, Layout Design, Color Theme, Slicers |

---

## 🛠️ Tools & Technologies

| Tool | Purpose |
|------|---------|
| **Python 3.10+** | Core programming language |
| **Pandas** | Data manipulation and analysis |
| **NumPy** | Numerical computations |
| **Matplotlib** | Static chart generation |
| **Seaborn** | Statistical heatmaps |
| **Chart.js** | Interactive dashboard charts |
| **HTML/CSS** | Dashboard frontend |
| **Power BI** | Enterprise BI dashboard (see guide) |
| **Excel** | Alternative analysis & pivot tables |

---

## 🧹 Data Cleaning Summary

| Issue | Method |
|-------|--------|
| Missing `City` (~2%) | Imputed with State-mode city |
| Missing `Profit` (~1%) | Imputed with Category median |
| Duplicate Order IDs | Removed, kept first occurrence |
| Date format | Parsed `DD-MM-YYYY` → Python `datetime` |
| String whitespace | `.str.strip().str.title()` applied |
| Derived columns | Margin %, Year, Month, Quarter, Sales Band |

---

## 📋 Power BI Setup

1. Open **Power BI Desktop** → `Get Data` → `Text/CSV`
2. Load `data/cleaned/india_sales_cleaned.csv`
3. In Power Query: verify column types
4. Create a `DateTable` using DAX: `CALENDAR(DATE(2023,1,1), DATE(2025,12,31))`
5. Add DAX Measures (see dashboard → Power BI Guide tab)
6. Apply the **Dark Professional** color theme (hex codes in guide)
7. Build 3 pages using the layout templates in the guide

---

## 📸 Screenshots

| Dashboard Overview | Product Analysis |
|-------------------|-----------------|
| _(Run pipeline to generate)_ | _(Run pipeline to generate)_ |

| Regional Analysis | Insights |
|-------------------|----------|
| _(Run pipeline to generate)_ | _(Run pipeline to generate)_ |

---

## 🤝 Contributing

Pull requests welcome. For major changes, open an issue first to discuss.

---

## 📄 License

MIT License — free to use for portfolio, academic, or commercial projects.

---

<div align="center">

**Built with ❤️ for the Indian Data Analytics community**  
🇮🇳 *Jai Hind*

</div>
