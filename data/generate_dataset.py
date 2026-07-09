"""
=============================================================
  India Business Sales Performance Analytics
  Dataset Generator — Synthetic Indian Sales Data
  Author: Data Analytics Team
  Date: June 2026
=============================================================
Generates a realistic 500+ row Indian sales dataset and saves
it to data/raw/india_sales_raw.csv
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

# ── Reproducibility ─────────────────────────────────────────
np.random.seed(42)
random.seed(42)

# ── Indian Geography Mapping ─────────────────────────────────
REGION_STATE_CITY = {
    "North": {
        "Delhi":         ["New Delhi", "Dwarka", "Rohini", "Karol Bagh"],
        "Uttar Pradesh": ["Lucknow", "Kanpur", "Agra", "Varanasi", "Meerut", "Noida"],
        "Punjab":        ["Ludhiana", "Amritsar", "Jalandhar", "Patiala"],
        "Haryana":       ["Gurugram", "Faridabad", "Panipat", "Ambala"],
        "Rajasthan":     ["Jaipur", "Jodhpur", "Udaipur", "Kota", "Ajmer"],
        "Himachal Pradesh": ["Shimla", "Manali", "Dharamshala"],
        "Uttarakhand":   ["Dehradun", "Haridwar", "Rishikesh"],
    },
    "South": {
        "Tamil Nadu":    ["Chennai", "Coimbatore", "Madurai", "Salem", "Trichy"],
        "Karnataka":     ["Bengaluru", "Mysuru", "Mangaluru", "Hubli", "Belagavi"],
        "Telangana":     ["Hyderabad", "Warangal", "Nizamabad", "Karimnagar"],
        "Andhra Pradesh":["Visakhapatnam", "Vijayawada", "Guntur", "Tirupati"],
        "Kerala":        ["Kochi", "Thiruvananthapuram", "Kozhikode", "Thrissur"],
    },
    "East": {
        "West Bengal":   ["Kolkata", "Howrah", "Durgapur", "Siliguri", "Asansol"],
        "Odisha":        ["Bhubaneswar", "Cuttack", "Rourkela", "Sambalpur"],
        "Bihar":         ["Patna", "Gaya", "Muzaffarpur", "Bhagalpur"],
        "Jharkhand":     ["Ranchi", "Jamshedpur", "Dhanbad", "Bokaro"],
        "Assam":         ["Guwahati", "Silchar", "Dibrugarh"],
    },
    "West": {
        "Maharashtra":   ["Mumbai", "Pune", "Nagpur", "Nashik", "Aurangabad", "Thane"],
        "Gujarat":       ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Gandhinagar"],
        "Madhya Pradesh":["Bhopal", "Indore", "Gwalior", "Jabalpur", "Ujjain"],
        "Goa":           ["Panaji", "Margao", "Vasco da Gama"],
        "Chhattisgarh":  ["Raipur", "Bhilai", "Bilaspur"],
    },
}

# ── Product Catalog (Category → Sub-category → Products) ─────
PRODUCT_CATALOG = {
    "Electronics": {
        "Mobile & Tablets": [
            ("Samsung Galaxy M34", 18999), ("Redmi Note 13", 14999),
            ("Realme Narzo 60", 12999), ("OnePlus Nord CE 3", 24999),
            ("Vivo V29", 22999), ("OPPO Reno 10", 26999),
            ("iQOO Z7 Pro", 21999), ("Motorola G84", 15999),
        ],
        "Laptops & Computers": [
            ("HP Pavilion 15", 52999), ("Dell Inspiron 15", 58999),
            ("Lenovo IdeaPad Slim 5", 49999), ("ASUS VivoBook 15", 44999),
            ("Acer Aspire 7", 55999), ("MSI Modern 14", 61999),
        ],
        "Audio & Wearables": [
            ("boAt Airdopes 141", 1299), ("JBL Tune 510BT", 2499),
            ("Sony WH-1000XM5", 24999), ("Noise ColorFit Ultra", 3499),
            ("Realme Buds Air 5", 2499), ("Zebronics Zeb-Sound Bomb", 799),
            ("boAt Wave Sigma", 1599), ("Fire-Boltt Phoenix", 1999),
        ],
        "Cameras & Accessories": [
            ("Canon EOS 1500D", 29999), ("Nikon D3500", 32999),
            ("GoPro Hero 11", 35999), ("Sony Alpha ZV-E10", 54999),
            ("DJI Mini 3", 48999),
        ],
        "Smart Home": [
            ("Mi Smart Bulb", 699), ("Syska Smart Plug", 499),
            ("Amazon Echo Dot", 3499), ("Google Nest Mini", 4499),
            ("Wipro Smart Fan", 2999),
        ],
    },
    "Clothing & Apparel": {
        "Men's Wear": [
            ("Peter England Formal Shirt", 1299), ("Levi's 511 Jeans", 2499),
            ("Van Heusen T-Shirt", 799), ("Arrow Blazer", 4999),
            ("ColorPlus Chinos", 1899), ("Louis Philippe Trousers", 2999),
        ],
        "Women's Wear": [
            ("W Salwar Kameez", 1599), ("Biba Kurti", 1199),
            ("FabIndia Silk Saree", 3499), ("AND Dress", 2299),
            ("Global Desi Lehenga", 4999), ("Aurelia Palazzo Set", 1799),
        ],
        "Kids' Wear": [
            ("H&M Kids T-Shirt", 699), ("Hopscotch Dress", 999),
            ("Mothercare Onesie", 799), ("Gini & Jony Jeans", 1299),
        ],
        "Footwear": [
            ("Bata Men's Oxford", 2199), ("Woodland Trekkers", 3499),
            ("Red Tape Loafers", 2799), ("Metro Heels", 1999),
            ("Nike Air Max (India Ed.)", 7999), ("Adidas Campus", 5999),
        ],
        "Ethnic Wear": [
            ("Manyavar Sherwani", 8999), ("Meena Bazaar Anarkali", 4499),
            ("Nalli Kanjivaram Saree", 12999), ("Fabrics of India Kurta", 1499),
        ],
    },
    "Home & Kitchen": {
        "Kitchen Appliances": [
            ("Prestige Pressure Cooker 5L", 2299), ("Bajaj Mixer Grinder 750W", 3499),
            ("Philips Air Fryer", 7999), ("Havells Toaster", 1799),
            ("Morphy Richards OTG", 5999), ("Pigeon Induction Cooktop", 1999),
            ("Wonderchef Cookware Set", 4999),
        ],
        "Furniture": [
            ("Nilkamal Chair", 2999), ("Durian Sofa Set", 45999),
            ("Urban Ladder Bookshelf", 8999), ("Pepperfry Coffee Table", 12999),
            ("IKEA Wardrobe (Billy)", 14999), ("Godrej Interio Bed", 28999),
        ],
        "Home Décor": [
            ("Fabindia Cushion Cover", 499), ("Portico Bedsheet Set", 1299),
            ("D'Décor Curtains", 2499), ("Bombay Dyeing Towel Set", 799),
            ("Nykaa Home Candles", 649), ("Houzzcraft Wall Art", 1499),
        ],
        "Cleaning & Storage": [
            ("Prestige Vacuum Cleaner", 5999), ("Hettich Storage Box", 899),
            ("Cello Storage Basket", 499), ("IFB Washing Machine 7kg", 26999),
        ],
    },
    "Health & Wellness": {
        "Fitness Equipment": [
            ("Lifelong Treadmill", 29999), ("Kore PVC Dumbbell Set", 1499),
            ("Boldfit Resistance Bands", 499), ("Decathlon Yoga Mat", 799),
            ("Hashtag Abs Roller", 349), ("Power Systems Pull-Up Bar", 1299),
        ],
        "Personal Care": [
            ("Philips Trimmer BT3231", 1499), ("Vega Hair Straightener", 999),
            ("Braun Face Epilator", 3999), ("Havells Blow Dryer", 1599),
            ("Oral-B Electric Brush", 2799),
        ],
        "Nutrition & Supplements": [
            ("MuscleBlaze Whey Protein 1kg", 2299), ("Himalaya Ashwagandha", 349),
            ("Patanjali Chyawanprash 1kg", 299), ("HealthKart Multivitamin", 799),
            ("Ensure Powder 400g", 1299), ("OZiva Plant Protein", 1999),
        ],
        "Ayurveda & Wellness": [
            ("Dabur Honitus Syrup", 149), ("Baidyanath Shilajit", 499),
            ("Kerala Ayurveda Oil", 399), ("Himalaya Neem Tablets", 199),
        ],
    },
    "Office & Stationery": {
        "Office Supplies": [
            ("Classmate Notebook Pack (5)", 299), ("Camel Watercolour Set", 399),
            ("Staedtler Pencil Set", 199), ("Luxor Pen Box (10)", 149),
            ("Leitz File Folder Set", 449), ("Kokuyo Camlin Sketch Pens", 199),
        ],
        "Office Equipment": [
            ("HP DeskJet 2331 Printer", 5999), ("Canon Pixma G3010", 12999),
            ("Epson L3150 Printer", 14999), ("Brother HL-L2321D Laser", 11999),
        ],
        "Stationery": [
            ("Faber-Castell Geometry Box", 349), ("Natraj Pencil Box", 99),
            ("Cello Ballpoint Pens 50pk", 299), ("Bilt Copy Paper Ream", 399),
        ],
    },
    "Food & Beverages": {
        "Packaged Foods": [
            ("Haldiram's Bhujia 1kg", 399), ("Britannia NutriChoice Biscuits", 149),
            ("Parle-G Biscuits 800g", 89), ("Bikaji Namkeen Assorted", 349),
            ("MTR Ready-to-Eat Pack", 199), ("ITC Aashirvaad Atta 5kg", 299),
        ],
        "Beverages": [
            ("Tata Tea Premium 500g", 299), ("Bru Coffee 200g", 249),
            ("Paper Boat Juice Pack (6)", 299), ("Real Activ Juice 1L", 149),
            ("Nescafé Classic 200g", 499), ("Tetley Green Tea 100 bags", 349),
        ],
        "Snacks & Sweets": [
            ("Amul Dark Chocolate Box", 499), ("Cadbury Assorted Box", 599),
            ("Bikano Kaju Katli 250g", 399), ("Gits Gulab Jamun Mix", 149),
        ],
    },
}

# ── Seasonal Weight by Month ─────────────────────────────────
# Reflects Indian seasonal shopping (Diwali Oct–Nov peak, Jan sales, etc.)
MONTHLY_DEMAND_WEIGHT = {
    1: 1.3, 2: 0.9, 3: 1.0, 4: 0.9,  5: 0.8, 6: 0.85,
    7: 0.9, 8: 0.95,9: 1.0, 10: 1.5, 11: 1.6, 12: 1.2
}

# ── Profit Margin by Category ────────────────────────────────
PROFIT_MARGIN = {
    "Electronics":        (0.05, 0.18),
    "Clothing & Apparel": (0.18, 0.40),
    "Home & Kitchen":     (0.12, 0.30),
    "Health & Wellness":  (0.20, 0.45),
    "Office & Stationery":(0.15, 0.35),
    "Food & Beverages":   (0.08, 0.22),
}


def random_date(start_year=2023, end_year=2025):
    start = datetime(start_year, 1, 1)
    end   = datetime(end_year, 12, 31)
    delta = end - start
    # weighted by month demand
    for _ in range(100):
        rand_days = random.randint(0, delta.days)
        candidate = start + timedelta(days=rand_days)
        weight    = MONTHLY_DEMAND_WEIGHT[candidate.month]
        if random.random() < weight / 1.6:
            return candidate
    return start + timedelta(days=random.randint(0, delta.days))


def generate_dataset(n_rows=600):
    rows = []
    order_ids = set()

    all_regions  = list(REGION_STATE_CITY.keys())
    all_cats     = list(PRODUCT_CATALOG.keys())

    for _ in range(n_rows):
        # Unique Order ID
        while True:
            oid = f"ORD-{random.randint(10000, 99999)}"
            if oid not in order_ids:
                order_ids.add(oid)
                break

        # Geography
        region = random.choices(
            all_regions,
            weights=[0.28, 0.30, 0.18, 0.24],  # North South East West
            k=1
        )[0]
        state  = random.choice(list(REGION_STATE_CITY[region].keys()))
        city   = random.choice(REGION_STATE_CITY[region][state])

        # Product
        cat     = random.choices(
            all_cats,
            weights=[0.28, 0.22, 0.18, 0.12, 0.08, 0.12],
            k=1
        )[0]
        subcat  = random.choice(list(PRODUCT_CATALOG[cat].keys()))
        product_info = random.choice(PRODUCT_CATALOG[cat][subcat])
        product_name, base_price = product_info

        # Quantity — skewed low (most orders 1–3 units)
        quantity = int(np.random.choice(
            [1, 2, 3, 4, 5, 6, 8, 10],
            p=[0.35, 0.25, 0.15, 0.10, 0.07, 0.04, 0.03, 0.01]
        ))

        # Price with ±10% market variation
        unit_price   = round(base_price * random.uniform(0.90, 1.10), 2)
        total_sales  = round(unit_price * quantity, 2)

        # Profit
        lo, hi       = PROFIT_MARGIN[cat]
        profit_pct   = random.uniform(lo, hi)
        profit       = round(total_sales * profit_pct, 2)

        order_date = random_date()

        rows.append({
            "Order ID":      oid,
            "Order Date":    order_date.strftime("%d-%m-%Y"),
            "Product Name":  product_name,
            "Category":      cat,
            "Sub-Category":  subcat,
            "City":          city,
            "State":         state,
            "Region":        region,
            "Quantity":      quantity,
            "Unit Price (INR)": unit_price,
            "Total Sales (INR)": total_sales,
            "Profit (INR)":  profit,
        })

    df = pd.DataFrame(rows)

    # ── Add realistic missing values (≈2%) ──────────────────
    missing_idx = df.sample(frac=0.02, random_state=7).index
    df.loc[missing_idx, "City"] = np.nan

    missing_idx2 = df.sample(frac=0.01, random_state=13).index
    df.loc[missing_idx2, "Profit (INR)"] = np.nan

    return df


if __name__ == "__main__":
    os.makedirs("data/raw", exist_ok=True)

    print("🔄 Generating synthetic Indian sales dataset...")
    df = generate_dataset(n_rows=600)

    out_path = "data/raw/india_sales_raw.csv"
    df.to_csv(out_path, index=False)

    print(f"✅ Dataset saved → {out_path}")
    print(f"   Shape   : {df.shape[0]} rows × {df.shape[1]} columns")
    print(f"   Columns : {list(df.columns)}")
    print(f"\n📋 Preview (first 5 rows):")
    print(df.head().to_string(index=False))
    print(f"\n📊 Category distribution:")
    print(df["Category"].value_counts().to_string())
    print(f"\n🗺️  Region distribution:")
    print(df["Region"].value_counts().to_string())
