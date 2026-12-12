import os
import random
from datetime import date, timedelta
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
os.makedirs(DATASET_DIR, exist_ok=True)


def build_dimensions():
    products = pd.DataFrame([
        ("PRD-101", "ProBook Ultrabook 15\"", "Electronics", "Laptops", 580.0, 790.0),
        ("PRD-102", "SoundMax ANC Headphones", "Electronics", "Audio", 115.0, 185.0),
        ("PRD-103", "VisionPro 4K Monitor 27\"", "Electronics", "Monitors", 245.0, 365.0),
        ("PRD-104", "PulseTrack Smartwatch", "Electronics", "Wearables", 130.0, 210.0),
        ("PRD-201", "AeroRun Knit Sneakers", "Fashion", "Footwear", 48.0, 95.0),
        ("PRD-202", "UrbanCraft Denim Jacket", "Fashion", "Outerwear", 54.0, 110.0),
        ("PRD-203", "Nomad Travel Backpack", "Fashion", "Accessories", 38.0, 82.0),
        ("PRD-204", "FlexFit Thermal Hoodie", "Fashion", "Activewear", 34.0, 74.0),
        ("PRD-301", "ErgoFlex Office Chair", "Home & Living", "Furniture", 165.0, 295.0),
        ("PRD-302", "BaristaPro Espresso Maker", "Home & Living", "Appliances", 190.0, 340.0),
        ("PRD-303", "PureAir HEPA Purifier", "Home & Living", "Appliances", 110.0, 205.0),
        ("PRD-304", "Lumina Smart Desk Lamp", "Home & Living", "Lighting", 32.0, 68.0),
        ("PRD-401", "GlowVita C Serum Kit", "Beauty & Wellness", "Skincare", 18.0, 52.0),
        ("PRD-402", "SonicClean Toothbrush", "Beauty & Wellness", "Personal Care", 24.0, 65.0),
        ("PRD-403", "ZenMist Aroma Diffuser", "Beauty & Wellness", "Wellness", 16.0, 44.0),
        ("PRD-404", "HydraLuxe Recovery Set", "Beauty & Wellness", "Skincare", 22.0, 62.0),
    ], columns=["Product_ID", "Product_Name", "Category", "Sub_Category", "Unit_Cost", "List_Price"])

    random.seed(101)
    first_names = [
        "Aarav", "Anurag", "Diya", "Rohan", "Neha", "Kabir", "Priya", "Siddharth",
        "Tanvi", "Vivaan", "Ishita", "Aditya", "Meera", "Devansh", "Riya", "Karan",
        "Sneha", "Vikram", "Pooja", "Arjun", "Kavya", "Manav", "Nandini", "Rahul"
    ]
    last_names = [
        "Pandey", "Patel", "Deshmukh", "Kulkarni", "Iyer", "Rao", "Nair", "Sharma",
        "Malhotra", "Kapoor", "Banerjee", "Verma", "Krishnan", "Joshi", "Mehta", "Shah"
    ]
    regions_cities = {
        "West": ["Mumbai", "Pune", "Ahmedabad", "Vadodara", "Surat"],
        "South": ["Bengaluru", "Hyderabad", "Chennai", "Kochi"],
        "North": ["Delhi", "Jaipur", "Chandigarh", "Lucknow"],
        "East": ["Kolkata", "Bhubaneswar", "Patna"],
        "Central": ["Indore", "Bhopal", "Nagpur", "Raipur"],
    }
    region_weights = ["West", "West", "West", "South", "South", "North", "North", "East", "Central"]
    segment_choices = ["Corporate", "VIP Loyal", "Regular", "New"]
    segment_probs = [0.16, 0.27, 0.37, 0.20]

    cust_rows = []
    for i in range(1, 351):
        cid = f"CUS-{i:04d}"
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        seg = np.random.choice(segment_choices, p=segment_probs)
        reg = random.choice(region_weights)
        city = random.choice(regions_cities[reg])
        signup_offset = random.randint(0, 700)
        signup_date = (date(2024, 1, 1) + timedelta(days=signup_offset)).strftime("%Y-%m-%d")
        loyalty = "Platinum" if seg == "VIP Loyal" else ("Gold" if seg == "Corporate" else ("Silver" if seg == "Regular" else "Bronze"))
        cust_rows.append((cid, name, seg, reg, city, signup_date, loyalty))

    customers = pd.DataFrame(
        cust_rows,
        columns=["Customer_ID", "Customer_Name", "Customer_Segment", "Region", "City", "Signup_Date", "Loyalty_Tier"]
    )

    dates = []
    cur = date(2026, 1, 1)
    end = date(2026, 12, 31)
    while cur <= end:
        dates.append({
            "Date": cur.strftime("%Y-%m-%d"),
            "Year": cur.year,
            "Quarter": f"Q{(cur.month - 1) // 3 + 1}",
            "Month_Num": cur.month,
            "Month_Name": cur.strftime("%b"),
            "Month_Year": cur.strftime("%b %Y"),
            "Day_of_Week": cur.strftime("%A"),
            "Is_Weekend": "Yes" if cur.weekday() >= 5 else "No",
        })
        cur += timedelta(days=1)
    dim_date = pd.DataFrame(dates)

    products.to_csv(os.path.join(DATASET_DIR, "dim_products.csv"), index=False)
    customers.to_csv(os.path.join(DATASET_DIR, "dim_customers.csv"), index=False)
    dim_date.to_csv(os.path.join(DATASET_DIR, "dim_date.csv"), index=False)
    return products, customers, dim_date


def build_raw_orders(products, customers, dim_date):
    random.seed(42)
    np.random.seed(42)

    # 1,200 clean baseline orders distributed across 12 months with realistic Q4 peak
    month_counts = {
        1: 72, 2: 65, 3: 82, 4: 88, 5: 94, 6: 98,
        7: 108, 8: 96, 9: 102, 10: 122, 11: 138, 12: 135
    }  # Sum = 1200

    prod_map = products.set_index("Product_ID").to_dict("index")
    cust_map = customers.set_index("Customer_ID").to_dict("index")
    cust_ids = customers["Customer_ID"].tolist()

    # Weighted product selection (Electronics & Fashion sell higher units/orders)
    prod_weights = (
        ["PRD-101"] * 5 + ["PRD-102"] * 8 + ["PRD-103"] * 6 + ["PRD-104"] * 7 +
        ["PRD-201"] * 10 + ["PRD-202"] * 7 + ["PRD-203"] * 9 + ["PRD-204"] * 8 +
        ["PRD-301"] * 5 + ["PRD-302"] * 5 + ["PRD-303"] * 6 + ["PRD-304"] * 7 +
        ["PRD-401"] * 9 + ["PRD-402"] * 7 + ["PRD-403"] * 6 + ["PRD-404"] * 7
    )

    channels = ["Organic Search", "Email Marketing", "Referral", "Paid Social"]
    pay_methods = ["UPI", "Credit Card", "Debit Card", "Net Banking"]

    rows = []
    oid = 10001
    for m, cnt in month_counts.items():
        max_day = 28 if m == 2 else (30 if m in (4, 6, 9, 11) else 31)
        for _ in range(cnt):
            d = random.randint(1, max_day)
            order_dt = date(2026, m, d)
            cid = random.choice(cust_ids)
            cinfo = cust_map[cid]
            seg = cinfo["Customer_Segment"]
            reg = cinfo["Region"]

            pid = random.choice(prod_weights)
            pinfo = prod_map[pid]
            cat = pinfo["Category"]
            list_price = pinfo["List_Price"]

            # Channel depends somewhat on customer segment
            if seg == "VIP Loyal":
                ch = np.random.choice(channels, p=[0.30, 0.38, 0.22, 0.10])
            elif seg == "Corporate":
                ch = np.random.choice(channels, p=[0.42, 0.30, 0.20, 0.08])
            elif seg == "New":
                ch = np.random.choice(channels, p=[0.22, 0.12, 0.14, 0.52])
            else:
                ch = np.random.choice(channels, p=[0.34, 0.24, 0.16, 0.26])

            # Quantity (Corporate orders occasionally buy bulk -> valid statistical outliers)
            if seg == "Corporate":
                if random.random() < 0.12:
                    qty = random.randint(6, 12)  # Valid B2B bulk outlier
                else:
                    qty = random.choice([1, 2, 2, 3, 4, 5])
            elif cat in ("Beauty & Wellness", "Fashion"):
                qty = random.choice([1, 1, 2, 2, 3, 4])
            else:
                qty = random.choice([1, 1, 1, 2, 2, 3])

            # Discount % (Paid Social & Q4 festive & Fashion carry deeper discounts)
            base_disc_choices = [0, 5, 10, 15, 20]
            if ch == "Paid Social" or cat == "Fashion":
                disc = np.random.choice([5, 10, 15, 20, 25, 30], p=[0.12, 0.20, 0.28, 0.22, 0.12, 0.06])
            elif m in (11, 12):
                disc = np.random.choice([5, 10, 15, 20, 25], p=[0.10, 0.25, 0.35, 0.20, 0.10])
            elif seg == "Corporate":
                disc = np.random.choice([0, 5, 10, 15], p=[0.25, 0.35, 0.25, 0.15])
            else:
                disc = np.random.choice(base_disc_choices, p=[0.20, 0.30, 0.28, 0.15, 0.07])

            # Slight price jitter +/- 2% around catalog price
            unit_price = round(list_price * random.uniform(0.98, 1.02), 2)

            # Delivery days by region (Central & East slightly slower)
            if reg in ("West", "South"):
                deliv = int(np.clip(round(np.random.normal(2.8, 1.0)), 1, 7))
            elif reg == "North":
                deliv = int(np.clip(round(np.random.normal(3.6, 1.2)), 1, 9))
            elif reg == "East":
                deliv = int(np.clip(round(np.random.normal(4.5, 1.4)), 2, 10))
            else:  # Central
                deliv = int(np.clip(round(np.random.normal(5.8, 1.8)), 2, 12))

            # Return probability driven by Fashion category, heavy discount, and slow delivery
            ret_prob = 0.035
            if cat == "Fashion":
                ret_prob += 0.12
            if deliv >= 6:
                ret_prob += 0.14
            if disc >= 20:
                ret_prob += 0.05
            if seg == "New":
                ret_prob += 0.03
            returned = "Yes" if random.random() < min(ret_prob, 0.45) else "No"

            # Customer rating strongly inversely correlated with Delivery_Days & Return_Status
            base_rating = 4.9 - (deliv * 0.16) - (0.65 if returned == "Yes" else 0.0) + np.random.normal(0, 0.28)
            rating = round(float(np.clip(base_rating, 1.0, 5.0)), 1)

            pay = np.random.choice(pay_methods, p=[0.40, 0.32, 0.18, 0.10])

            rows.append({
                "Order_ID": f"ORD-{oid}",
                "Order_Date": order_dt.strftime("%Y-%m-%d"),
                "Customer_ID": cid,
                "Customer_Segment": seg,
                "Region": reg,
                "Product_ID": pid,
                "Category": cat,
                "Acquisition_Channel": ch,
                "Payment_Method": pay,
                "Quantity": qty,
                "Unit_Price": unit_price,
                "Discount_Pct": float(disc),
                "Delivery_Days": float(deliv),
                "Customer_Rating": rating,
                "Return_Status": returned,
                "Temp_ETL_Flag": "BATCH_2026_OK",
                "Legacy_Audit_Note": "" if random.random() < 0.7 else "legacy_sync",
            })
            oid += 1

    df = pd.DataFrame(rows)

    # Inject realistic data quality issues for Task 3 & Task 4 cleaning:
    # 1. Missing values (NaN)
    rng = np.random.default_rng(2026)
    nan_rating_idx = rng.choice(df.index, size=54, replace=False)
    df.loc[nan_rating_idx, "Customer_Rating"] = np.nan

    nan_deliv_idx = rng.choice(df.index, size=34, replace=False)
    df.loc[nan_deliv_idx, "Delivery_Days"] = np.nan

    nan_disc_idx = rng.choice(df.index, size=28, replace=False)
    df.loc[nan_disc_idx, "Discount_Pct"] = np.nan

    nan_chan_idx = rng.choice(df.index, size=18, replace=False)
    df.loc[nan_chan_idx, "Acquisition_Channel"] = np.nan

    # 2. Casing and trailing/leading whitespace anomalies
    messy_pay_idx = rng.choice(df.index, size=45, replace=False)
    for idx in messy_pay_idx:
        val = df.loc[idx, "Payment_Method"]
        df.loc[idx, "Payment_Method"] = random.choice([f" {val.lower()} ", val.upper(), f"  {val}"])

    messy_reg_idx = rng.choice(df.index, size=30, replace=False)
    for idx in messy_reg_idx:
        val = df.loc[idx, "Region"]
        df.loc[idx, "Region"] = random.choice([f" {val.lower()}", val.upper(), f"{val} "])

    messy_ret_idx = rng.choice(df.index, size=25, replace=False)
    for idx in messy_ret_idx:
        val = df.loc[idx, "Return_Status"]
        df.loc[idx, "Return_Status"] = random.choice([val.lower(), f" {val.upper()} "])

    # 3. Erroneous delivery outlier values (to be caught & imputed)
    bad_deliv_idx = rng.choice(df.index.difference(nan_deliv_idx), size=6, replace=False)
    df.loc[bad_deliv_idx[:3], "Delivery_Days"] = 999.0
    df.loc[bad_deliv_idx[3:], "Delivery_Days"] = -2.0

    # 4. Append 8 corrupted/impossible records (negative quantity, zero/negative price, invalid date)
    corrupt_rows = df.sample(8, random_state=77).copy().reset_index(drop=True)
    corrupt_rows["Order_ID"] = [f"ORD-ERR-{i+1}" for i in range(8)]
    corrupt_rows.loc[0:2, "Quantity"] = [-1, -2, 0]
    corrupt_rows.loc[3:5, "Unit_Price"] = [-45.0, 0.0, -120.0]
    corrupt_rows.loc[6:7, "Order_Date"] = ["2026-13-45", "invalid_date"]

    # 5. Append 20 exact duplicate rows
    dup_rows = df.sample(20, random_state=99).copy()

    raw_df = pd.concat([df, corrupt_rows, dup_rows], ignore_index=True)
    raw_df = raw_df.sample(frac=1.0, random_state=123).reset_index(drop=True)
    raw_df.to_csv(os.path.join(DATASET_DIR, "ecommerce_orders_raw.csv"), index=False)

    print(f"Generated raw orders: {len(raw_df)} rows x {len(raw_df.columns)} cols")
    print(f"Generated dim_products: {len(products)} rows, dim_customers: {len(customers)} rows, dim_date: {len(dim_date)} rows")


if __name__ == "__main__":
    prods, custs, ddate = build_dimensions()
    build_raw_orders(prods, custs, ddate)
