# NovaCart E-Commerce & Customer Analytics — End-to-End Capstone Project

**Author:** Anurag Pandey  
**Internship:** InternNova Data Analytics Internship — Week 6 Final Capstone  
**Tools:** Python (`pandas`, `numpy`, `matplotlib`, `seaborn`), Jupyter Notebook, Power BI (`.pbip` / TMDL / DAX / Power Query M), Git & GitHub  

---

## 1. Project Overview

This capstone project delivers a full-stack data analytics solution for **NovaCart**, a multi-category omnichannel e-commerce retailer operating across five Indian regions (`West`, `North`, `South`, `East`, `Central`). Using **1,228 raw transaction records** (Jan–Dec 2026), the project implements an end-to-end pipeline spanning **data cleaning, exploratory data analysis (EDA), statistical outlier & correlation modeling, six executive visualizations, an interactive Star Schema Power BI dashboard, and actionable business strategy**.

---

## 2. Problem Statement

Despite steady top-line order growth throughout 2026, NovaCart leadership observed **margin compression in high-revenue categories, elevated return rates in specific regions and acquisition channels, and inconsistent customer satisfaction**. The objective of this analysis is to:
1. Clean and standardize raw transactional data into an analytics-ready dataset and Star Schema.
2. Quantify the key drivers of **net revenue, profit margin, customer rating, and product returns**.
3. Surface high-performing vs. underperforming segments, categories, channels, and regions.
4. Provide measurable, data-driven recommendations to improve profitability and customer retention.

---

## 3. Dataset Description

The project models four relational CSV tables in `dataset/` (documented in [`dataset/data_dictionary.md`](dataset/data_dictionary.md)):

| File | Rows | Columns | Role |
|---|---|---|---|
| `ecommerce_orders_raw.csv` | 1,228 | 17 | Raw transactional log with intentional duplicates, nulls, bad dates, and formatting anomalies |
| `ecommerce_orders_clean.csv` | 1,200 | 29 | Cleaned, validated, and feature-engineered fact table |
| `dim_customers.csv` | 350 | 7 | Customer dimension (`Customer_ID`, `Customer_Segment`, `Region`, `City`, `Loyalty_Tier`) |
| `dim_products.csv` | 16 | 6 | Product catalog (`Product_ID`, `Product_Name`, `Category`, `Sub_Category`, `Unit_Cost`, `List_Price`) |
| `dim_date.csv` | 365 | 8 | Conformed 2026 calendar dimension (`Date`, `Quarter`, `Month_Num`, `Month_Name`, `Is_Weekend`) |

---

## 4. Tools Used

- **Version Control & Collaboration:** Git (`2.52.0`) & GitHub (structured `main` branch workflow with atomic conventional commits)
- **Data Engineering & Statistical EDA:** Python 3.14, `pandas`, `numpy`, Jupyter Notebook (`notebooks/ecommerce_capstone_eda.ipynb`)
- **Data Visualization:** `matplotlib`, `seaborn`
- **Business Intelligence:** Microsoft Power BI Project (`.pbip`, TMDL Semantic Model, Power Query M, DAX Measures) + interactive HTML companion dashboard
- **Reporting & Presentation:** `python-docx`, `reportlab` (PDF Report & 16:9 Executive Presentation Deck)

---

## 5. Data Cleaning Process

Implemented in [`src/02_data_cleaning_and_eda.py`](src/02_data_cleaning_and_eda.py) and mirrored in [`power_bi_project/power_query_cleaning.m`](power_bi_project/power_query_cleaning.m):

1. **Schema Pruning:** Dropped 2 legacy ETL audit fields (`Temp_ETL_Flag`, `Legacy_Audit_Note`).
2. **Text Standardization:** Trimmed whitespace and standardized casing across `Region`, `Return_Status`, `Acquisition_Channel`, and `Payment_Method` (preserving uppercase `UPI`).
3. **Deduplication:** Removed **20 exact duplicate `Order_ID` rows**.
4. **Validity Filtering:** Dropped **2 corrupted date records** and **6 non-positive `Quantity`/`Unit_Price` rows** (`<= 0`).
5. **Anomaly Correction & Domain-Aware Imputation:**
   - Flagged **6 impossible `Delivery_Days` entries** (`999` and `-2`) and imputed **40 missing/invalid delivery values** using **Region medians**.
   - Imputed **28 missing `Discount_Pct`** values via **Category medians**.
   - Imputed **18 missing `Acquisition_Channel`** values via **Customer Segment mode**.
   - Imputed **54 missing `Customer_Rating`** values via **Category + Return_Status medians**.
6. **Feature Engineering:** Joined `Unit_Cost` from `dim_products.csv` and derived `Gross_Sales`, `Discount_Amount`, `Net_Sales`, `Total_Cost`, `Profit`, `Profit_Margin_Pct`, `Is_Returned`, and `Delivery_Tier`.
7. **Post-Cleaning Verification:** **1,200 clean rows × 29 columns**, **0 missing values**, **0 duplicate `Order_ID`s**.

---

## 6. Exploratory Data Analysis (EDA)

### Headline Performance KPIs (FY 2026)

| Metric | Value |
|---|---|
| **Total Net Revenue** | **$379,870.60** (Gross: $429,192.27) |
| **Total Net Profit** | **$132,954.60** |
| **Overall Profit Margin %** | **35.00%** |
| **Total Clean Orders / Units** | **1,200 Orders / 2,757 Units** |
| **Average Order Value (AOV)** | **$316.56** |
| **Average Customer Rating** | **4.29 / 5.00** |
| **Overall Return Rate** | **10.00%** |

### Descriptive Statistics & Outliers

- **`Net_Sales`:** Mean = **$316.56**, Median = **$181.85**, IQR = **$238.48** (Q1 `$104.92`, Q3 `$343.40`), Max = **$8,846.06** (positively skewed `8.34`). Under the `1.5 × IQR` rule (upper fence `$701.11`), **103 orders (8.58%)** are statistical outliers — verified as legitimate high-quantity **Corporate** and **Electronics** bulk orders rather than data errors.
- **`Delivery_Days`:** Mean = **3.44 days**, Median = **3.00 days**, Max = **10 days**; **22 orders (1.83%)** exceed the upper fence of `7.0 days`, concentrated in `Central` and `East`.
- **Key Correlations (Pearson `r`):**
  - `Delivery_Days` vs `Customer_Rating`: **`r = -0.587`** (strong negative impact of slow shipping on satisfaction)
  - `Is_Returned` vs `Customer_Rating`: **`r = -0.539`** (returns strongly depress ratings)
  - `Discount_Pct` vs `Profit_Margin_Pct`: **`r = -0.380`** (promotional discounting erodes unit margins)

---

## 7. Visualizations

All six analytical charts are stored in `visualizations/` and embedded in [`notebooks/ecommerce_capstone_eda.ipynb`](notebooks/ecommerce_capstone_eda.ipynb):

1. **Monthly Net Revenue, Profit & Order Volume Trend:**  
   ![Monthly Trend](visualizations/01_monthly_revenue_profit_trend.png)
2. **Category Revenue, Profit Margin & Return Rate Diagnostic:**  
   ![Category Performance](visualizations/02_category_revenue_profit_margin.png)
3. **Customer Segment Value & Marketing Channel Efficiency:**  
   ![Segment & Channel](visualizations/03_customer_segment_channel_analysis.png)
4. **Correlation Heatmap of Financial & Operational Metrics:**  
   ![Correlation Heatmap](visualizations/04_correlation_heatmap.png)
5. **Regional Delivery Speed vs. Satisfaction & Returns:**  
   ![Delivery Impact](visualizations/05_delivery_days_vs_rating_returns.png)
6. **Outlier Distribution & Discount Margin Erosion:**  
   ![Outliers & Discounts](visualizations/06_discount_margin_and_outliers.png)

---

## 8. Power BI Dashboard

The Power BI Project is stored in [`power_bi_project/NovaCart_Capstone_Dashboard.pbip`](power_bi_project/NovaCart_Capstone_Dashboard.pbip) with a 4-table **1:* Star Schema** (`Fact_Orders` linked to `Dim_Customers`, `Dim_Products`, `Dim_Date`), **10 DAX measures** (`dax_measures.dax`), **5 KPI cards**, **4 slicers** (`Quarter`, `Region`, `Category`, `Customer Segment`), and **5 interactive visuals** (Clustered Column, Monthly Line, Segment Donut, Regional Bar, Delivery-vs-Rating Scatter). An interactive browser companion is also available at [`power_bi_project/interactive_dashboard.html`](power_bi_project/interactive_dashboard.html).

![Power BI Star Schema](power_bi_project/screenshots/pbi_01_data_model_star_schema.png)
![Power BI Dashboard Overview](power_bi_project/screenshots/pbi_02_dashboard_overview.png)
![Power BI Filtered Q4](power_bi_project/screenshots/pbi_03_dashboard_filtered_q4.png)

---

## 9. Key Business Insights

1. **Revenue vs. Profit Divergence Across Categories:** `Electronics` leads revenue (**$168,822.90**, 44.4% share) at a modest **23.09%** margin, whereas `Home & Living` generates the **highest total profit ($41,170.01, 39.82% margin)** and `Beauty & Wellness` achieves a **60.07%** margin with only **3.72%** returns.
2. **Fashion Return & Discount Drain:** `Fashion` generates the highest order volume (**348 orders**) and highest average discount (**15.68%**), yet suffers a **20.11% return rate** — over 5× higher than Beauty & Wellness.
3. **Central Region Logistics Bottleneck:** `Central` underperforms all regions (**$33,299.15** revenue) while averaging **5.88 delivery days** (vs. `2.79` days in West/South), cutting ratings to **3.86** and inflating returns to **17.60%**. Across all regions, `Slow (5+d)` deliveries double return rates (**16.74% vs. 8.43%** for Express).
4. **Corporate B2B & VIP Loyalty Economics:** `Corporate` accounts for **34.6% of total revenue ($131,408.33)** with a **$573.84 AOV** (2.5× VIP Loyal's `$230.85`), while `VIP Loyal` delivers the highest segment margin (**37.82%**).
5. **Marketing Channel Efficiency Gap:** `Organic Search` ($132.1K, 35.59% margin) and `Email Marketing` ($109.3K, 36.48% margin, 8.28% returns) vastly outperform `Paid Social`, which relies on heavy discounts (**15.75%**) and yields **30.15% margin** with **12.85% returns**.
6. **Strong Q4 Festive Acceleration:** Q4 (Oct–Dec) contributes **$121,366.61 (32.0% of annual revenue)** and **395 orders**, peaking in December at **$43,832.53**.

---

## 10. Data-Driven Business Recommendations

1. **Launch a Central Region Micro-Fulfillment Hub (Target: Delivery <= 3.2 Days):** Relocating fast-moving inventory closer to Indore/Bhopal/Nagpur addresses the `r = -0.587` delivery-to-rating penalty, aiming to cut `Central` returns from **17.60%** toward the West/South benchmark (~8.5%) and unlock higher repeat purchases.
2. **Cap Promotional Discounts on Fashion & Paid Social at 15% + Add Fit Guidance:** Since discounts `>= 25%` compress margins to `~29%` and elevate return rates, replacing blanket Paid Social Fashion discounts with interactive sizing guides and loyalty credits can recover **4–6 percentage points of margin** while lowering Fashion's **20.11%** return rate.
3. **Cross-Sell High-Margin Beauty & Home Bundles via Email & Referral Loops:** Reallocate 20% of Paid Social spend toward `Email Marketing` (36.48% margin) and `Referral` (37.48% margin) campaigns bundling `Home & Living` and `Beauty & Wellness` SKUs, especially targeting `Corporate` and `VIP Loyal` cohorts.
4. **Pre-Stock & Tier-Price Q4 Electronics & Corporate Bulk Demand:** Use Q3 inventory staging and tiered B2B volume pricing (instead of flat percentage discounts) ahead of the Oct–Dec surge to protect Electronics margins above **24%** during peak volume.

---

## 11. Conclusion

By integrating **Git/GitHub version control**, **reproducible Python data cleaning and statistical EDA**, **executive visualizations**, and a **Star Schema Power BI dashboard**, this capstone transforms 1,228 noisy e-commerce logs into clear operational strategy: fixing Central-region delivery delays, curbing margin-eroding Fashion/Paid-Social discounts, and scaling high-margin Home & Beauty retention loops.

---

## 12. Repository Structure & Deliverables

- [`notebooks/ecommerce_capstone_eda.ipynb`](notebooks/ecommerce_capstone_eda.ipynb) — Executed Jupyter Notebook with full cleaning, EDA, and embedded plots
- [`src/`](src/) — Reproducible Python pipeline (`01` through `06`)
- [`dataset/`](dataset/) — Raw CSV, clean CSV, Star Schema dimension CSVs, and data dictionary
- [`visualizations/`](visualizations/) — 6 high-resolution PNG charts
- [`power_bi_project/`](power_bi_project/) — `.pbip` Power BI project, DAX, Power Query M, interactive HTML dashboard, and screenshots
- [`presentation/Week_6_Capstone_Presentation.pdf`](presentation/Week_6_Capstone_Presentation.pdf) — 10-slide executive presentation deck
- [`Anurag_assignment_week_6.pdf`](Anurag_assignment_week_6.pdf) & [`Anurag_assignment_week_6.docx`](Anurag_assignment_week_6.docx) — Complete formal assignment report
- [`docs/git_workflow_guide.md`](docs/git_workflow_guide.md) — Git & GitHub setup, commit log, and push/pull/clone verification guide
