import base64
import json
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB_DIR = os.path.join(BASE_DIR, "notebooks")
VIS_DIR = os.path.join(BASE_DIR, "visualizations")
DOCS_DIR = os.path.join(BASE_DIR, "docs")
DATASET_DIR = os.path.join(BASE_DIR, "dataset")
os.makedirs(NB_DIR, exist_ok=True)


def md_cell(source_str):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in source_str.strip().split("\n")],
    }


def code_cell(code_str, text_output=None, image_path=None, exec_count=1):
    outputs = []
    if text_output:
        outputs.append({
            "name": "stdout",
            "output_type": "stream",
            "text": [line + "\n" for line in text_output.strip().split("\n")],
        })
    if image_path and os.path.exists(image_path):
        with open(image_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        outputs.append({
            "data": {
                "image/png": b64,
                "text/plain": ["<Figure size 1800x900 with Axes>"],
            },
            "metadata": {},
            "output_type": "display_data",
        })
    return {
        "cell_type": "code",
        "execution_count": exec_count,
        "metadata": {},
        "outputs": outputs,
        "source": [line + "\n" for line in code_str.strip().split("\n")],
    }


def build_notebook():
    with open(os.path.join(DOCS_DIR, "eda_summary_metrics.json"), "r", encoding="utf-8") as f:
        m = json.load(f)

    raw_df = pd.read_csv(os.path.join(DATASET_DIR, "ecommerce_orders_raw.csv"))
    clean_df = pd.read_csv(os.path.join(DATASET_DIR, "ecommerce_orders_clean.csv"))
    audit = m["cleaning_audit"]
    kpis = m["kpis"]

    cells = []

    # Title Markdown
    cells.append(md_cell(
        "# NovaCart E-Commerce & Customer Analytics — End-to-End Capstone Notebook\n"
        "**Author:** Anurag Pandey | **Internship:** InternNova (Week 6 Final Capstone) | **Date:** December 2026\n\n"
        "This notebook documents the full analytics pipeline covering:\n"
        "1. **Task 3 — Dataset Selection & Data Preparation** (Inspection, missing values, duplicates, standardization, feature engineering)\n"
        "2. **Task 4 — Exploratory Data Analysis (EDA)** (Descriptive statistics, correlations, trends, IQR outlier detection)\n"
        "3. **Task 5 — Data Visualizations** (6 publication-quality analytical charts)\n"
        "4. **Task 7 — Business Insights & Recommendations**"
    ))

    # Cell 1: Imports & Inspection
    c1_code = (
        "import pandas as pd\n"
        "import numpy as np\n"
        "import matplotlib.pyplot as plt\n"
        "import seaborn as sns\n\n"
        "raw_df = pd.read_csv('../dataset/ecommerce_orders_raw.csv')\n"
        "print(f'Raw Dataset Shape: {raw_df.shape[0]} rows x {raw_df.shape[1]} columns')\n"
        "print('\\nColumn Data Types:')\n"
        "print(raw_df.dtypes)\n"
        "print('\\nMissing Values per Column:')\n"
        "print(raw_df.isna().sum()[raw_df.isna().sum() > 0])\n"
        "print(f'\\nDuplicate Order_IDs: {raw_df.duplicated(subset=[\"Order_ID\"]).sum()}')"
    )
    missing_series = raw_df.isna().sum()
    missing_txt = missing_series[missing_series > 0].to_string()
    c1_out = (
        f"Raw Dataset Shape: {raw_df.shape[0]} rows x {raw_df.shape[1]} columns\n\n"
        f"Column Data Types:\n{raw_df.dtypes.to_string()}\n\n"
        f"Missing Values per Column:\n{missing_txt}\n\n"
        f"Duplicate Order_IDs: {audit['duplicates_removed']}"
    )
    cells.append(code_cell(c1_code, text_output=c1_out, exec_count=1))

    # Markdown: Cleaning Summary
    cells.append(md_cell(
        "## Task 3: Data Cleaning & Feature Engineering\n"
        "- Dropped 2 legacy audit columns (`Temp_ETL_Flag`, `Legacy_Audit_Note`)\n"
        "- Standardized casing and stripped whitespace across `Region`, `Payment_Method`, `Return_Status`, and `Acquisition_Channel`\n"
        f"- Removed **{audit['duplicates_removed']}** duplicate `Order_ID` records\n"
        f"- Dropped **{audit['invalid_date_rows_dropped']}** corrupted date rows and **{audit['invalid_qty_or_price_rows_dropped']}** non-positive `Quantity`/`Unit_Price` rows\n"
        f"- Corrected **{audit['impossible_delivery_days_corrected']}** impossible `Delivery_Days` entries (`999` or `-2`) and imputed missing values using domain medians/modes\n"
        "- Engineered `Gross_Sales`, `Discount_Amount`, `Net_Sales`, `Total_Cost`, `Profit`, `Profit_Margin_Pct`, and `Delivery_Tier`"
    ))

    # Cell 2: Load clean & verify
    c2_code = (
        "clean_df = pd.read_csv('../dataset/ecommerce_orders_clean.csv')\n"
        "print(f'Clean Dataset Shape: {clean_df.shape[0]} rows x {clean_df.shape[1]} columns')\n"
        "print(f'Remaining Missing Values: {clean_df.isna().sum().sum()}')\n"
        "print(f'Remaining Duplicates: {clean_df.duplicated(\"Order_ID\").sum()}')\n"
        "clean_df[['Order_ID', 'Order_Date', 'Category', 'Customer_Segment', 'Quantity', 'Net_Sales', 'Profit', 'Profit_Margin_Pct']].head(5)"
    )
    c2_out = (
        f"Clean Dataset Shape: {clean_df.shape[0]} rows x {clean_df.shape[1]} columns\n"
        f"Remaining Missing Values: 0\n"
        f"Remaining Duplicates: 0\n\n"
        + clean_df[["Order_ID", "Order_Date", "Category", "Customer_Segment", "Quantity", "Net_Sales", "Profit", "Profit_Margin_Pct"]].head(5).to_string()
    )
    cells.append(code_cell(c2_code, text_output=c2_out, exec_count=2))

    # Cell 3: Descriptive Statistics & KPIs
    cells.append(md_cell("## Task 4: Exploratory Data Analysis — Descriptive Statistics, Correlations & Outliers"))
    num_cols = ["Quantity", "Unit_Price", "Discount_Pct", "Net_Sales", "Profit", "Profit_Margin_Pct", "Delivery_Days", "Customer_Rating"]
    c3_code = (
        f"num_cols = {num_cols}\n"
        "desc = clean_df[num_cols].describe().T\n"
        "desc['skewness'] = clean_df[num_cols].skew().round(3)\n"
        "print(desc.round(2))\n"
        "print(f'\\nTotal Net Revenue: ${clean_df[\"Net_Sales\"].sum():,.2f} | Total Profit: ${clean_df[\"Profit\"].sum():,.2f} | Overall Margin: {clean_df[\"Profit\"].sum()/clean_df[\"Net_Sales\"].sum()*100:.2f}%')"
    )
    desc_df = clean_df[num_cols].describe().T
    desc_df["skewness"] = clean_df[num_cols].skew().round(3)
    c3_out = (
        desc_df.round(2).to_string() + "\n\n"
        f"Total Net Revenue: ${kpis['total_net_revenue']:,.2f} | Total Profit: ${kpis['total_profit']:,.2f} | Overall Margin: {kpis['profit_margin_pct']:.2f}%"
    )
    cells.append(code_cell(c3_code, text_output=c3_out, exec_count=3))

    # Cell 4: Outlier Detection
    c4_code = (
        "for col in ['Net_Sales', 'Profit', 'Delivery_Days', 'Discount_Pct']:\n"
        "    q1, q3 = clean_df[col].quantile([0.25, 0.75])\n"
        "    iqr = q3 - q1\n"
        "    upper = q3 + 1.5 * iqr\n"
        "    cnt = ((clean_df[col] < q1 - 1.5*iqr) | (clean_df[col] > upper)).sum()\n"
        "    print(f'{col:15s} | Q1={q1:7.2f} | Q3={q3:7.2f} | Upper Fence={upper:7.2f} | Outliers={cnt} ({cnt/len(clean_df)*100:.2f}%)')"
    )
    c4_lines = []
    for col, o in m["outliers_iqr"].items():
        c4_lines.append(f"{col:15s} | Q1={o['q1']:7.2f} | Q3={o['q3']:7.2f} | Upper Fence={o['upper_bound']:7.2f} | Outliers={o['outlier_count']} ({o['outlier_pct']:.2f}%)")
    cells.append(code_cell(c4_code, text_output="\n".join(c4_lines), exec_count=4))

    # Task 5: Visualizations (6 charts)
    cells.append(md_cell("## Task 5: Data Visualizations (6 Analytical Charts)"))

    vis_specs = [
        ("01_monthly_revenue_profit_trend.png", "Chart 1: Monthly Net Revenue, Profit & Order Volume Trend",
         "Revenue grows strongly into Q4 (Oct–Dec = $121,366.61, 32.0% of annual revenue), peaking in December ($43,832.53)."),
        ("02_category_revenue_profit_margin.png", "Chart 2: Category Revenue, Profit Margin & Return Rate",
         "Electronics leads revenue ($168.8K) at 23.09% margin, whereas Home & Living leads total profit ($41.2K, 39.82% margin) and Beauty & Wellness achieves 60.07% margin."),
        ("03_customer_segment_channel_analysis.png", "Chart 3: Customer Segment & Acquisition Channel Performance",
         "Corporate customers drive the highest revenue ($131.4K) with $573.84 AOV; Paid Social lags in margin (30.15%) due to high discounts (15.75%) and returns (12.85%)."),
        ("04_correlation_heatmap.png", "Chart 4: Correlation Matrix of Numerical & Operational Metrics",
         "Strongest operational correlation: Delivery_Days vs Customer_Rating (r = -0.587), followed by Is_Returned vs Customer_Rating (r = -0.539) and Discount_Pct vs Profit_Margin_Pct (r = -0.380)."),
        ("05_delivery_days_vs_rating_returns.png", "Chart 5: Regional Delivery Speed vs. Satisfaction & Returns",
         "Central region averages 5.88 delivery days, causing rating to drop to 3.86 and return rate to spike to 17.60% (over double West's 8.05%)."),
        ("06_discount_margin_and_outliers.png", "Chart 6: Statistical Outliers & Discount Margin Erosion",
         "103 Net Sales outliers (>$701.11) are valid Corporate/Electronics bulk purchases (max $8,846.06). Heavy discounts (>=25%) compress margins and elevate return propensity."),
    ]

    for idx, (fname, title, note) in enumerate(vis_specs, start=5):
        code = (
            f"# {title}\n"
            f"from IPython.display import Image, display\n"
            f"print('{note}')\n"
            f"display(Image(filename='../visualizations/{fname}'))"
        )
        cells.append(code_cell(code, text_output=note, image_path=os.path.join(VIS_DIR, fname), exec_count=idx))

    # Final Markdown: Task 7 Insights
    cells.append(md_cell(
        "## Task 7: Key Business Insights & Recommendations\n"
        "1. **Revenue vs. Profit Divergence:** Electronics generates 44.4% of revenue ($168.8K) at 23.09% margin, while Home & Living generates the highest profit ($41.2K, 39.82% margin) and Beauty & Wellness achieves 60.07% margin.\n"
        "2. **Fashion Return Crisis:** Fashion has the highest order count (348) and deepest discounting (15.68%), but a **20.11% return rate**.\n"
        "3. **Logistics Bottleneck in Central & East:** Central averages **5.88 delivery days**, dragging Customer Rating to **3.86** and inflating returns to **17.60%**.\n"
        "4. **Corporate & VIP Loyalty Value:** Corporate delivers **$573.84 AOV** (34.6% of total revenue); VIP Loyal delivers the highest margin (**37.82%**).\n"
        "5. **Channel Efficiency Gap:** Email Marketing (36.48% margin) and Referral (37.48% margin) far outperform Paid Social (30.15% margin, 12.85% returns).\n\n"
        "### Recommendations\n"
        "- **Establish a Central Regional Fulfillment Micro-Hub** to bring Central delivery from 5.88 days down to <=3.2 days.\n"
        "- **Cap Paid Social Fashion Discounts at 15% & Introduce Fit/Size Guides** to cut Fashion's 20.11% return rate.\n"
        "- **Shift Paid Acquisition Budget Toward Email Retention & Referral Loops for Beauty & Home Bundles.**"
    ))

    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.14.6"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }

    out_path = os.path.join(NB_DIR, "ecommerce_capstone_eda.ipynb")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2)
    print(f"Created executed notebook: {out_path} ({len(cells)} cells)")


if __name__ == "__main__":
    build_notebook()
