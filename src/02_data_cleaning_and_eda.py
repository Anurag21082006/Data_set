import json
import os
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
DOCS_DIR = os.path.join(BASE_DIR, "docs")
os.makedirs(DOCS_DIR, exist_ok=True)


def run_cleaning_and_eda():
    raw_path = os.path.join(DATASET_DIR, "ecommerce_orders_raw.csv")
    prod_path = os.path.join(DATASET_DIR, "dim_products.csv")
    cust_path = os.path.join(DATASET_DIR, "dim_customers.csv")

    raw_df = pd.read_csv(raw_path)
    products = pd.read_csv(prod_path)
    customers = pd.read_csv(cust_path)

    print("=== 1. RAW DATA INSPECTION ===")
    print(f"Raw Shape: {raw_df.shape[0]} rows x {raw_df.shape[1]} columns")
    raw_missing = raw_df.isna().sum().to_dict()
    raw_dups = int(raw_df.duplicated(subset=["Order_ID"]).sum())
    print("Missing values (raw):", {k: int(v) for k, v in raw_missing.items() if v > 0})
    print("Duplicate Order_ID rows:", raw_dups)

    df = raw_df.copy()

    # Step A: Drop redundant legacy ETL columns
    dropped_cols = ["Temp_ETL_Flag", "Legacy_Audit_Note"]
    df = df.drop(columns=dropped_cols)

    # Step B: Standardize text/categorical columns
    df["Region"] = df["Region"].astype(str).str.strip().str.title()
    df["Return_Status"] = df["Return_Status"].astype(str).str.strip().str.title()
    df["Payment_Method"] = (
        df["Payment_Method"]
        .astype(str)
        .str.strip()
        .str.title()
        .replace({"Upi": "UPI"})
    )
    # Preserve NaN in Acquisition_Channel before cleaning strings
    df["Acquisition_Channel"] = df["Acquisition_Channel"].apply(
        lambda x: np.nan if pd.isna(x) else str(x).strip().title()
    )

    # Step C: Remove duplicate Order_IDs
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["Order_ID"], keep="first").reset_index(drop=True)
    dups_removed = before_dedup - len(df)

    # Step D: Parse & validate Order_Date, Quantity, Unit_Price
    df["Order_Date_Parsed"] = pd.to_datetime(df["Order_Date"], format="%Y-%m-%d", errors="coerce")
    bad_dates = int(df["Order_Date_Parsed"].isna().sum())
    bad_qty_price = int(((df["Quantity"] <= 0) | (df["Unit_Price"] <= 0)).sum())
    df = df[df["Order_Date_Parsed"].notna() & (df["Quantity"] > 0) & (df["Unit_Price"] > 0)].copy()
    df["Order_Date"] = df["Order_Date_Parsed"].dt.strftime("%Y-%m-%d")
    df["Order_Month_Num"] = df["Order_Date_Parsed"].dt.month
    df["Order_Month"] = df["Order_Date_Parsed"].dt.strftime("%b")
    df["Order_Quarter"] = "Q" + ((df["Order_Month_Num"] - 1) // 3 + 1).astype(str)
    df = df.drop(columns=["Order_Date_Parsed"])

    # Step E: Flag impossible Delivery_Days (<1 or >30) as NaN, then impute
    impossible_deliv = int(((df["Delivery_Days"] < 1) | (df["Delivery_Days"] > 30)).sum())
    df.loc[(df["Delivery_Days"] < 1) | (df["Delivery_Days"] > 30), "Delivery_Days"] = np.nan

    # Impute missing values cleanly using domain-aware group statistics
    deliv_missing_before = int(df["Delivery_Days"].isna().sum())
    df["Delivery_Days"] = df["Delivery_Days"].fillna(
        df.groupby("Region")["Delivery_Days"].transform("median")
    ).round(0)

    disc_missing_before = int(df["Discount_Pct"].isna().sum())
    df["Discount_Pct"] = df["Discount_Pct"].fillna(
        df.groupby("Category")["Discount_Pct"].transform("median")
    )

    chan_missing_before = int(df["Acquisition_Channel"].isna().sum())
    df["Acquisition_Channel"] = df["Acquisition_Channel"].fillna(
        df.groupby("Customer_Segment")["Acquisition_Channel"].transform(lambda s: s.mode().iloc[0])
    )

    rating_missing_before = int(df["Customer_Rating"].isna().sum())
    df["Customer_Rating"] = df["Customer_Rating"].fillna(
        df.groupby(["Category", "Return_Status"])["Customer_Rating"].transform("median")
    ).round(1)

    # Step F: Join product unit cost and compute financial & operational metrics
    df = df.merge(products[["Product_ID", "Product_Name", "Sub_Category", "Unit_Cost"]], on="Product_ID", how="left")
    df["Quantity"] = df["Quantity"].astype(int)
    df["Delivery_Days"] = df["Delivery_Days"].astype(int)
    df["Gross_Sales"] = (df["Quantity"] * df["Unit_Price"]).round(2)
    df["Discount_Amount"] = (df["Gross_Sales"] * (df["Discount_Pct"] / 100.0)).round(2)
    df["Net_Sales"] = (df["Gross_Sales"] - df["Discount_Amount"]).round(2)
    df["Total_Cost"] = (df["Quantity"] * df["Unit_Cost"]).round(2)
    df["Profit"] = (df["Net_Sales"] - df["Total_Cost"]).round(2)
    df["Profit_Margin_Pct"] = ((df["Profit"] / df["Net_Sales"]) * 100.0).round(2)
    df["Is_Returned"] = (df["Return_Status"] == "Yes").astype(int)
    df["Delivery_Tier"] = pd.cut(
        df["Delivery_Days"],
        bins=[0, 2, 4, 30],
        labels=["Express (1-2d)", "Standard (3-4d)", "Slow (5+d)"]
    ).astype(str)

    # Sort chronologically by Order_Date and Order_ID
    df = df.sort_values(["Order_Date", "Order_ID"]).reset_index(drop=True)

    clean_path = os.path.join(DATASET_DIR, "ecommerce_orders_clean.csv")
    df.to_csv(clean_path, index=False)

    print(f"\n=== 2. CLEAN DATASET SUMMARY ===")
    print(f"Clean Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"Remaining Nulls: {int(df.isna().sum().sum())} | Remaining Duplicates: {int(df.duplicated('Order_ID').sum())}")

    # === 3. EXPLORATORY DATA ANALYSIS ===
    num_cols = [
        "Quantity", "Unit_Price", "Discount_Pct", "Net_Sales",
        "Profit", "Profit_Margin_Pct", "Delivery_Days", "Customer_Rating"
    ]
    desc = df[num_cols].describe().T
    desc["skewness"] = df[num_cols].skew()
    desc_dict = {
        col: {
            "count": int(row["count"]),
            "mean": round(float(row["mean"]), 2),
            "std": round(float(row["std"]), 2),
            "min": round(float(row["min"]), 2),
            "q25": round(float(row["25%"]), 2),
            "median": round(float(row["50%"]), 2),
            "q75": round(float(row["75%"]), 2),
            "max": round(float(row["max"]), 2),
            "skewness": round(float(row["skewness"]), 3),
        }
        for col, row in desc.iterrows()
    }

    corr_cols = ["Quantity", "Unit_Price", "Discount_Pct", "Net_Sales", "Profit", "Profit_Margin_Pct", "Delivery_Days", "Customer_Rating", "Is_Returned"]
    corr_matrix = df[corr_cols].corr().round(3).to_dict()

    # Outlier detection (IQR method)
    outliers_info = {}
    for col in ["Net_Sales", "Profit", "Delivery_Days", "Discount_Pct"]:
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        out_mask = (df[col] < lower) | (df[col] > upper)
        outliers_info[col] = {
            "q1": round(float(q1), 2),
            "q3": round(float(q3), 2),
            "iqr": round(float(iqr), 2),
            "lower_bound": round(float(lower), 2),
            "upper_bound": round(float(upper), 2),
            "outlier_count": int(out_mask.sum()),
            "outlier_pct": round(float(out_mask.mean() * 100), 2),
        }

    # Business KPIs
    total_revenue = round(float(df["Net_Sales"].sum()), 2)
    gross_revenue = round(float(df["Gross_Sales"].sum()), 2)
    total_profit = round(float(df["Profit"].sum()), 2)
    overall_margin = round(float((total_profit / total_revenue) * 100), 2)
    total_orders = int(len(df))
    total_units = int(df["Quantity"].sum())
    aov = round(float(df["Net_Sales"].mean()), 2)
    avg_rating = round(float(df["Customer_Rating"].mean()), 2)
    return_rate = round(float(df["Is_Returned"].mean() * 100), 2)
    unique_customers = int(df["Customer_ID"].nunique())

    # Aggregations
    monthly = (
        df.groupby(["Order_Month_Num", "Order_Month"])
        .agg(
            Orders=("Order_ID", "count"),
            Revenue=("Net_Sales", "sum"),
            Profit=("Profit", "sum"),
            Avg_Order_Value=("Net_Sales", "mean"),
        )
        .reset_index()
        .sort_values("Order_Month_Num")
    )
    monthly["Margin_Pct"] = ((monthly["Profit"] / monthly["Revenue"]) * 100).round(2)

    by_category = (
        df.groupby("Category")
        .agg(
            Orders=("Order_ID", "count"),
            Units=("Quantity", "sum"),
            Revenue=("Net_Sales", "sum"),
            Profit=("Profit", "sum"),
            Avg_Discount=("Discount_Pct", "mean"),
            Return_Rate=("Is_Returned", "mean"),
            Avg_Rating=("Customer_Rating", "mean"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    by_category["Margin_Pct"] = ((by_category["Profit"] / by_category["Revenue"]) * 100).round(2)
    by_category["Return_Rate"] = (by_category["Return_Rate"] * 100).round(2)

    by_region = (
        df.groupby("Region")
        .agg(
            Orders=("Order_ID", "count"),
            Revenue=("Net_Sales", "sum"),
            Profit=("Profit", "sum"),
            Avg_Delivery_Days=("Delivery_Days", "mean"),
            Avg_Rating=("Customer_Rating", "mean"),
            Return_Rate=("Is_Returned", "mean"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    by_region["Margin_Pct"] = ((by_region["Profit"] / by_region["Revenue"]) * 100).round(2)
    by_region["Return_Rate"] = (by_region["Return_Rate"] * 100).round(2)

    by_segment = (
        df.groupby("Customer_Segment")
        .agg(
            Customers=("Customer_ID", "nunique"),
            Orders=("Order_ID", "count"),
            Revenue=("Net_Sales", "sum"),
            Profit=("Profit", "sum"),
            AOV=("Net_Sales", "mean"),
            Avg_Discount=("Discount_Pct", "mean"),
            Return_Rate=("Is_Returned", "mean"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    by_segment["Margin_Pct"] = ((by_segment["Profit"] / by_segment["Revenue"]) * 100).round(2)
    by_segment["Return_Rate"] = (by_segment["Return_Rate"] * 100).round(2)

    by_channel = (
        df.groupby("Acquisition_Channel")
        .agg(
            Orders=("Order_ID", "count"),
            Revenue=("Net_Sales", "sum"),
            Profit=("Profit", "sum"),
            Avg_Discount=("Discount_Pct", "mean"),
            Return_Rate=("Is_Returned", "mean"),
            Avg_Rating=("Customer_Rating", "mean"),
        )
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    by_channel["Margin_Pct"] = ((by_channel["Profit"] / by_channel["Revenue"]) * 100).round(2)
    by_channel["Return_Rate"] = (by_channel["Return_Rate"] * 100).round(2)

    by_delivery_tier = (
        df.groupby("Delivery_Tier")
        .agg(
            Orders=("Order_ID", "count"),
            Avg_Rating=("Customer_Rating", "mean"),
            Return_Rate=("Is_Returned", "mean"),
            Revenue=("Net_Sales", "sum"),
        )
        .reset_index()
    )
    by_delivery_tier["Return_Rate"] = (by_delivery_tier["Return_Rate"] * 100).round(2)

    by_payment = (
        df.groupby("Payment_Method")
        .agg(Orders=("Order_ID", "count"), Revenue=("Net_Sales", "sum"))
        .reset_index()
        .sort_values("Orders", ascending=False)
    )

    by_quarter = (
        df.groupby("Order_Quarter")
        .agg(Orders=("Order_ID", "count"), Revenue=("Net_Sales", "sum"), Profit=("Profit", "sum"))
        .reset_index()
        .sort_values("Order_Quarter")
    )
    by_quarter["Margin_Pct"] = ((by_quarter["Profit"] / by_quarter["Revenue"]) * 100).round(2)

    top_products = (
        df.groupby(["Product_ID", "Product_Name", "Category"])
        .agg(Orders=("Order_ID", "count"), Units=("Quantity", "sum"), Revenue=("Net_Sales", "sum"), Profit=("Profit", "sum"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )

    summary = {
        "cleaning_audit": {
            "raw_rows": int(len(raw_df)),
            "raw_cols": int(len(raw_df.columns)),
            "dropped_legacy_columns": dropped_cols,
            "duplicates_removed": dups_removed,
            "invalid_date_rows_dropped": bad_dates,
            "invalid_qty_or_price_rows_dropped": bad_qty_price,
            "impossible_delivery_days_corrected": impossible_deliv,
            "imputed_delivery_days": deliv_missing_before,
            "imputed_discount_pct": disc_missing_before,
            "imputed_acquisition_channel": chan_missing_before,
            "imputed_customer_rating": rating_missing_before,
            "clean_rows": int(len(df)),
            "clean_cols": int(len(df.columns)),
        },
        "kpis": {
            "total_net_revenue": total_revenue,
            "gross_revenue": gross_revenue,
            "total_profit": total_profit,
            "profit_margin_pct": overall_margin,
            "total_orders": total_orders,
            "total_units_sold": total_units,
            "average_order_value": aov,
            "avg_customer_rating": avg_rating,
            "return_rate_pct": return_rate,
            "unique_customers": unique_customers,
        },
        "descriptive_stats": desc_dict,
        "correlations": corr_matrix,
        "outliers_iqr": outliers_info,
        "monthly": monthly.round(2).to_dict("records"),
        "by_quarter": by_quarter.round(2).to_dict("records"),
        "by_category": by_category.round(2).to_dict("records"),
        "by_region": by_region.round(2).to_dict("records"),
        "by_segment": by_segment.round(2).to_dict("records"),
        "by_channel": by_channel.round(2).to_dict("records"),
        "by_delivery_tier": by_delivery_tier.round(2).to_dict("records"),
        "by_payment": by_payment.round(2).to_dict("records"),
        "top_products": top_products.head(8).round(2).to_dict("records"),
    }

    metrics_path = os.path.join(DOCS_DIR, "eda_summary_metrics.json")
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    print("\n=== 3. KEY BUSINESS KPIs ===")
    for k, v in summary["kpis"].items():
        print(f"  {k}: {v}")
    print("\n=== 4. CATEGORY BREAKDOWN ===")
    print(by_category.to_string(index=False))
    print("\n=== 5. REGION BREAKDOWN ===")
    print(by_region.to_string(index=False))
    print("\n=== 6. DELIVERY TIER IMPACT ===")
    print(by_delivery_tier.to_string(index=False))
    print("\n=== 7. KEY CORRELATIONS ===")
    print("  Discount_Pct vs Profit_Margin_Pct:", corr_matrix["Discount_Pct"]["Profit_Margin_Pct"])
    print("  Delivery_Days vs Customer_Rating:", corr_matrix["Delivery_Days"]["Customer_Rating"])
    print("  Delivery_Days vs Is_Returned:", corr_matrix["Delivery_Days"]["Is_Returned"])
    print("  Quantity vs Net_Sales:", corr_matrix["Quantity"]["Net_Sales"])
    print("\nSaved clean dataset and eda_summary_metrics.json successfully.")


if __name__ == "__main__":
    run_cleaning_and_eda()
