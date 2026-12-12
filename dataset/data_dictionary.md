# NovaCart E-Commerce & Customer Analytics — Data Dictionary

## 1. Fact Table: `ecommerce_orders_raw.csv` & `ecommerce_orders_clean.csv`

| Column | Data Type | Description |
|---|---|---|
| `Order_ID` | String | Unique transaction identifier (`ORD-10001` to `ORD-11200`). |
| `Order_Date` | Date (`YYYY-MM-DD`) | Date the customer placed the order (Jan 1 – Dec 31, 2026). |
| `Customer_ID` | String | Foreign key linking to `dim_customers.csv` (`CUS-0001` to `CUS-0350`). |
| `Customer_Segment` | Categorical | Customer tier (`Corporate`, `VIP Loyal`, `Regular`, `New`). |
| `Region` | Categorical | Geographic sales region (`West`, `South`, `North`, `East`, `Central`). |
| `Product_ID` | String | Foreign key linking to `dim_products.csv` (`PRD-101` to `PRD-404`). |
| `Category` | Categorical | Product category (`Electronics`, `Fashion`, `Home & Living`, `Beauty & Wellness`). |
| `Acquisition_Channel` | Categorical | Marketing attribution channel (`Organic Search`, `Email Marketing`, `Referral`, `Paid Social`). |
| `Payment_Method` | Categorical | Payment mode used (`UPI`, `Credit Card`, `Debit Card`, `Net Banking`). |
| `Quantity` | Integer | Units purchased per order (positive whole numbers). |
| `Unit_Price` | Float (USD) | Transactional selling price per unit before discount. |
| `Discount_Pct` | Float (%) | Promotional discount applied (0% to 30%). |
| `Delivery_Days` | Float (Days) | Days elapsed from order placement to doorstep delivery. |
| `Customer_Rating` | Float (1.0–5.0) | Post-delivery customer satisfaction rating. |
| `Return_Status` | Categorical | Whether the order was returned (`Yes` / `No`). |
| `Gross_Sales` | Float (USD) *(Clean only)* | `Quantity * Unit_Price`. |
| `Discount_Amount` | Float (USD) *(Clean only)* | `Gross_Sales * (Discount_Pct / 100)`. |
| `Net_Sales` | Float (USD) *(Clean only)* | `Gross_Sales - Discount_Amount`. |
| `Total_Cost` | Float (USD) *(Clean only)* | `Quantity * Unit_Cost` (joined from `dim_products.csv`). |
| `Profit` | Float (USD) *(Clean only)* | `Net_Sales - Total_Cost`. |
| `Profit_Margin_Pct` | Float (%) *(Clean only)* | `(Profit / Net_Sales) * 100`. |
| `Delivery_Tier` | Categorical *(Clean only)* | `Express (1-2d)`, `Standard (3-4d)`, `Slow (5+d)`. |

*(Note: `Temp_ETL_Flag` and `Legacy_Audit_Note` appear in `ecommerce_orders_raw.csv` as legacy audit fields and are dropped during data cleaning.)*

## 2. Dimension Tables (Power BI Star Schema)

- **`dim_customers.csv`**: `Customer_ID`, `Customer_Name`, `Customer_Segment`, `Region`, `City`, `Signup_Date`, `Loyalty_Tier`
- **`dim_products.csv`**: `Product_ID`, `Product_Name`, `Category`, `Sub_Category`, `Unit_Cost`, `List_Price`
- **`dim_date.csv`**: `Date`, `Year`, `Quarter`, `Month_Num`, `Month_Name`, `Month_Year`, `Day_of_Week`, `Is_Weekend`
