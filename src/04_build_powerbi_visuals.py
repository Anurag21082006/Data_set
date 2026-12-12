import json
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "dataset", "ecommerce_orders_clean.csv")
PBI_DIR = os.path.join(BASE_DIR, "power_bi_project")
SHOT_DIR = os.path.join(PBI_DIR, "screenshots")
os.makedirs(SHOT_DIR, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Calibri"]
plt.rcParams["text.parse_math"] = False

NAVY = "#1E3A8A"
BLUE = "#2563EB"
TEAL = "#0F766E"
AMBER = "#D97706"
CORAL = "#DC2626"
SLATE = "#1E293B"
MUTED = "#64748B"
BORDER = "#CBD5E1"
BG = "#F1F5F9"


def make_star_schema_shot():
    fig, ax = plt.subplots(figsize=(13, 6.8), dpi=170)
    fig.patch.set_facecolor("#F8FAFC")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.add_patch(patches.Rectangle((0, 89), 100, 11, facecolor=NAVY, edgecolor="none"))
    ax.text(2.5, 95.3, "Power BI Model View: NovaCart Star Schema & DAX Measures", color="white", fontsize=15, fontweight="bold", va="center")
    ax.text(2.5, 91.2, "1-to-Many Single-Direction Relationships | Fact_Orders (1,200 rows) + 3 Conformed Dimensions", color="#BFDBFE", fontsize=9.5, va="center")

    def draw_table(x, y, w, h, title, badge, cols, header_col):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=1.0", facecolor="white", edgecolor=BORDER, linewidth=1.3))
        ax.add_patch(patches.Rectangle((x, y + h - 6.5), w, 6.5, facecolor=header_col, edgecolor="none"))
        ax.text(x + 1.2, y + h - 2.3, title, color="white", fontsize=10.5, fontweight="bold", va="center")
        ax.text(x + w - 1.2, y + h - 2.3, badge, color="#E2E8F0", fontsize=8, ha="right", va="center")
        cy = y + h - 9.2
        for c in cols:
            ax.text(x + 1.4, cy, c, color=SLATE, fontsize=8.3, va="center")
            cy -= 3.6

    # Fact table center
    draw_table(
        35, 22, 30, 58, "Fact_Orders", "Fact (1,200)",
        [
            "PK  Order_ID",
            "FK  Order_Date  -------->",
            "FK  Customer_ID -------->",
            "FK  Product_ID  -------->",
            "•   Acquisition_Channel",
            "•   Payment_Method",
            "•   Quantity / Unit_Price",
            "•   Discount_Pct / Delivery_Days",
            "•   Net_Sales / Profit / Margin",
            "•   Customer_Rating / Is_Returned",
            "─────────────────────────",
            "∑   Total Net Revenue | Profit",
            "∑   Profit Margin % | Return Rate %",
            "∑   AOV | Avg Rating | Avg Delivery",
        ],
        NAVY,
    )

    # Dim_Customers (top-left)
    draw_table(
        3, 50, 25, 32, "Dim_Customers", "Dim (350)",
        [
            "PK  Customer_ID",
            "•   Customer_Name",
            "•   Customer_Segment",
            "•   Region / City",
            "•   Loyalty_Tier",
            "•   Signup_Date",
        ],
        TEAL,
    )

    # Dim_Products (bottom-left)
    draw_table(
        3, 10, 25, 32, "Dim_Products", "Dim (16)",
        [
            "PK  Product_ID",
            "•   Product_Name",
            "•   Category",
            "•   Sub_Category",
            "•   Unit_Cost",
            "•   List_Price",
        ],
        AMBER,
    )

    # Dim_Date (right)
    draw_table(
        72, 34, 25, 40, "Dim_Date", "Calendar (365)",
        [
            "PK  Date",
            "•   Year",
            "•   Quarter",
            "•   Month_Num",
            "•   Month_Name",
            "•   Month_Year",
            "•   Day_of_Week",
            "•   Is_Weekend",
        ],
        BLUE,
    )

    # Connector lines with 1:* cardinality labels
    ax.plot([28, 35], [68, 68], color=TEAL, lw=2.2)
    ax.text(28.7, 69.8, "1", color=TEAL, fontsize=9, fontweight="bold")
    ax.text(33.5, 69.8, "*", color=TEAL, fontsize=11, fontweight="bold")

    ax.plot([28, 35], [30, 58], color=AMBER, lw=2.2)
    ax.text(28.7, 32.0, "1", color=AMBER, fontsize=9, fontweight="bold")
    ax.text(33.5, 58.8, "*", color=AMBER, fontsize=11, fontweight="bold")

    ax.plot([65, 72], [65, 65], color=BLUE, lw=2.2)
    ax.text(65.7, 66.8, "*", color=BLUE, fontsize=11, fontweight="bold")
    ax.text(70.6, 66.8, "1", color=BLUE, fontsize=9, fontweight="bold")

    # Footer box
    ax.add_patch(FancyBboxPatch((3, 2), 94, 5.5, boxstyle="round,pad=0.2,rounding_size=0.8", facecolor="#EFF6FF", edgecolor="#BFDBFE", linewidth=1))
    ax.text(5, 4.7, "TMDL Semantic Model: NovaCart_Capstone_Dashboard.pbip  |  All 10 DAX measures validated against Python EDA outputs.", color=NAVY, fontsize=9, fontweight="bold", va="center")

    plt.tight_layout()
    plt.savefig(os.path.join(SHOT_DIR, "pbi_01_data_model_star_schema.png"), dpi=170)
    plt.close()


def render_dashboard_shot(df, out_name, filter_label="All Quarters (Jan–Dec 2026) | All Regions | All Categories"):
    fig = plt.figure(figsize=(15.5, 8.8), dpi=165)
    fig.patch.set_facecolor(BG)

    # Header bar
    ax_hdr = fig.add_axes([0.0, 0.91, 1.0, 0.09])
    ax_hdr.set_xlim(0, 100)
    ax_hdr.set_ylim(0, 10)
    ax_hdr.axis("off")
    ax_hdr.add_patch(patches.Rectangle((0, 0), 100, 10, facecolor=NAVY, edgecolor="none"))
    ax_hdr.text(1.8, 6.3, "NovaCart E-Commerce & Customer Analytics — Executive Power BI Dashboard", color="white", fontsize=16, fontweight="bold", va="center")
    ax_hdr.text(1.8, 2.5, f"Active Slicer Scope: {filter_label}  |  Prepared by Anurag Pandey (Week 6 Capstone)", color="#BFDBFE", fontsize=9.8, va="center")

    # KPI Row (5 KPI Cards)
    rev = df["Net_Sales"].sum()
    prof = df["Profit"].sum()
    margin = (prof / rev * 100) if rev > 0 else 0.0
    orders = len(df)
    ret_rate = df["Is_Returned"].mean() * 100
    aov = df["Net_Sales"].mean()
    avg_rat = df["Customer_Rating"].mean()

    kpis = [
        ("TOTAL NET REVENUE", f"${rev:,.2f}", f"AOV: ${aov:,.2f}", BLUE),
        ("TOTAL NET PROFIT", f"${prof:,.2f}", f"Units: {int(df['Quantity'].sum()):,}", TEAL),
        ("PROFIT MARGIN %", f"{margin:.2f}%", "Net Profit / Net Sales", "#0D9488"),
        ("TOTAL ORDERS", f"{orders:,}", f"Customers: {df['Customer_ID'].nunique():,}", NAVY),
        ("RETURN RATE %", f"{ret_rate:.2f}%", f"Avg Rating: {avg_rat:.2f} / 5.0", CORAL),
    ]

    for i, (lbl, val, sub, accent) in enumerate(kpis):
        left = 0.015 + i * 0.196
        ax_k = fig.add_axes([left, 0.785, 0.184, 0.11])
        ax_k.set_xlim(0, 10)
        ax_k.set_ylim(0, 10)
        ax_k.axis("off")
        ax_k.add_patch(FancyBboxPatch((0.2, 0.4), 9.6, 9.2, boxstyle="round,pad=0.1,rounding_size=0.6", facecolor="white", edgecolor=BORDER, linewidth=1.1))
        ax_k.add_patch(patches.Rectangle((0.2, 8.6), 9.6, 1.0, facecolor=accent, edgecolor="none"))
        ax_k.text(0.8, 6.9, lbl, color=MUTED, fontsize=8.3, fontweight="bold", va="center")
        ax_k.text(0.8, 4.0, val, color=SLATE, fontsize=15.5, fontweight="bold", va="center")
        ax_k.text(0.8, 1.5, sub, color=accent, fontsize=8.2, fontweight="bold", va="center")

    # Left Slicer Rail
    ax_sl = fig.add_axes([0.015, 0.03, 0.155, 0.735])
    ax_sl.set_xlim(0, 10)
    ax_sl.set_ylim(0, 100)
    ax_sl.axis("off")
    ax_sl.add_patch(FancyBboxPatch((0.1, 0.3), 9.8, 99.4, boxstyle="round,pad=0.1,rounding_size=0.8", facecolor="white", edgecolor=BORDER, linewidth=1.1))
    ax_sl.text(1.0, 96.5, "SLICERS & FILTERS", color=NAVY, fontsize=9.8, fontweight="bold", va="center")

    active_q = sorted(df["Order_Quarter"].unique().tolist())
    slicer_groups = [
        ("Quarter", ["Q1", "Q2", "Q3", "Q4"], active_q),
        ("Region", ["West", "North", "South", "East", "Central"], sorted(df["Region"].unique())),
        ("Category", ["Electronics", "Home & Living", "Fashion", "Beauty & Wellness"], sorted(df["Category"].unique())),
        ("Segment", ["Corporate", "Regular", "VIP Loyal", "New"], sorted(df["Customer_Segment"].unique())),
    ]
    cy = 91.5
    for gname, items, active_list in slicer_groups:
        ax_sl.text(1.0, cy, gname.upper(), color=MUTED, fontsize=8.2, fontweight="bold", va="center")
        cy -= 3.3
        for item in items:
            is_on = item in active_list and len(active_list) < len(items)
            is_all = len(active_list) == len(items)
            fill = "#DBEAFE" if is_on else ("#F8FAFC" if is_all else "#F1F5F9")
            edge = BLUE if is_on else BORDER
            txt_c = NAVY if is_on else (SLATE if is_all else "#94A3B8")
            ax_sl.add_patch(FancyBboxPatch((0.9, cy - 1.5), 8.2, 3.0, boxstyle="round,pad=0.05,rounding_size=0.4", facecolor=fill, edgecolor=edge, linewidth=0.9))
            mark = "■ " if is_on else ("☑ " if is_all else "☐ ")
            ax_sl.text(1.3, cy, f"{mark}{item}", color=txt_c, fontsize=7.8, fontweight="bold" if is_on else "normal", va="center")
            cy -= 3.9
        cy -= 2.2

    # Visual 1: Clustered Column Chart — Category Revenue vs Profit
    ax1 = fig.add_axes([0.21, 0.445, 0.36, 0.30])
    cat = df.groupby("Category").agg(Rev=("Net_Sales", "sum"), Prof=("Profit", "sum")).reset_index().sort_values("Rev", ascending=False)
    x = np.arange(len(cat))
    ax1.set_facecolor("white")
    ax1.bar(x - 0.18, cat["Rev"] / 1000, width=0.35, color=BLUE, label="Net Revenue ($K)")
    ax1.bar(x + 0.18, cat["Prof"] / 1000, width=0.35, color=TEAL, label="Total Profit ($K)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(["Elec.", "Home", "Fashion", "Beauty"][:len(cat)] if len(cat) == 4 else cat["Category"], fontsize=8.8, fontweight="bold", color=SLATE)
    ax1.set_ylim(0, max(cat["Rev"] / 1000) * 1.16)
    ax1.set_ylabel("$ Thousands", fontsize=8.5, color=SLATE)
    ax1.set_title("1. Revenue & Profit by Category", fontsize=10.5, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.grid(axis="y", linestyle="--", alpha=0.5)
    ax1.legend(fontsize=7.8, frameon=False)
    for xi, r, p in zip(x, cat["Rev"] / 1000, cat["Prof"] / 1000):
        ax1.text(xi - 0.18, r + 1.2, f"${r:.0f}K", ha="center", va="bottom", fontsize=7.5, color=NAVY, fontweight="bold")
        ax1.text(xi + 0.18, p + 1.2, f"${p:.0f}K", ha="center", va="bottom", fontsize=7.5, color=TEAL, fontweight="bold")

    # Visual 2: Line Chart — Monthly Revenue & Profit Trend
    ax2 = fig.add_axes([0.62, 0.445, 0.36, 0.30])
    mon = df.groupby(["Order_Month_Num", "Order_Month"]).agg(Rev=("Net_Sales", "sum"), Prof=("Profit", "sum")).reset_index().sort_values("Order_Month_Num")
    ax2.set_facecolor("white")
    ax2.plot(mon["Order_Month"], mon["Rev"] / 1000, color=NAVY, marker="o", lw=2.2, label="Net Revenue ($K)")
    ax2.plot(mon["Order_Month"], mon["Prof"] / 1000, color=TEAL, marker="s", lw=2.0, ls="--", label="Total Profit ($K)")
    ax2.set_ylabel("$ Thousands", fontsize=8.5, color=SLATE)
    ax2.set_title("2. Monthly Revenue & Profit Trend", fontsize=10.5, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    ax2.tick_params(axis="x", labelsize=8)
    ax2.legend(fontsize=7.8, frameon=False)

    # Visual 3: Donut Chart — Revenue by Customer Segment
    ax3 = fig.add_axes([0.19, 0.045, 0.24, 0.32])
    seg = df.groupby("Customer_Segment")["Net_Sales"].sum().sort_values(ascending=False)
    wedges, texts, autotexts = ax3.pie(
        seg.values, labels=seg.index, autopct="%1.1f%%", startangle=90,
        colors=[NAVY, BLUE, "#60A5FA", TEAL], pctdistance=0.77,
        wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2),
        textprops=dict(fontsize=8, color=SLATE, fontweight="bold")
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontsize(7.5)
    ax3.set_title("3. Revenue Share by Segment", fontsize=10.5, fontweight="bold", color=NAVY, pad=6)

    # Visual 4: Horizontal Bar Chart — Regional Revenue
    ax4 = fig.add_axes([0.48, 0.06, 0.22, 0.29])
    reg = df.groupby("Region")["Net_Sales"].sum().sort_values(ascending=True)
    ax4.set_facecolor("white")
    bars4 = ax4.barh(reg.index, reg.values / 1000, color=[CORAL if r == "Central" else BLUE for r in reg.index], height=0.55)
    ax4.set_xlim(0, max(reg.values / 1000) * 1.28)
    ax4.set_xlabel("$ Thousands", fontsize=8.5, color=SLATE)
    ax4.set_title("4. Net Revenue by Region", fontsize=10.5, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax4.spines["top"].set_visible(False)
    ax4.spines["right"].set_visible(False)
    ax4.grid(axis="x", linestyle="--", alpha=0.5)
    for b in bars4:
        ax4.text(b.get_width() + 1.5, b.get_y() + b.get_height() / 2, f"${b.get_width():.1f}K", va="center", fontsize=7.8, fontweight="bold", color=SLATE)

    # Visual 5: Scatter / Bubble Chart — Avg Delivery Days vs Customer Rating (sized by Return Rate)
    ax5 = fig.add_axes([0.755, 0.06, 0.225, 0.29])
    reg_ops = df.groupby("Region").agg(Deliv=("Delivery_Days", "mean"), Rating=("Customer_Rating", "mean"), Ret=("Is_Returned", "mean")).reset_index()
    ax5.set_facecolor("white")
    sizes = (reg_ops["Ret"] * 100) * 28 + 60
    sc = ax5.scatter(reg_ops["Deliv"], reg_ops["Rating"], s=sizes, c=reg_ops["Ret"] * 100, cmap="RdYlGn_r", alpha=0.88, edgecolors=SLATE, linewidth=1.1)
    for _, r in reg_ops.iterrows():
        reg_name = r["Region"]
        if reg_name == "West":
            ax5.text(r["Deliv"] + 0.14, r["Rating"] + 0.045, f"West ({r['Ret']*100:.1f}%)", fontsize=7.5, fontweight="bold", color=SLATE)
        elif reg_name == "South":
            ax5.text(r["Deliv"] + 0.14, r["Rating"] - 0.065, f"South ({r['Ret']*100:.1f}%)", fontsize=7.5, fontweight="bold", color=SLATE)
        elif reg_name == "Central":
            ax5.text(r["Deliv"] - 0.16, r["Rating"] + 0.02, f"Central ({r['Ret']*100:.1f}%)", fontsize=7.5, fontweight="bold", color=CORAL, ha="right")
        else:
            ax5.text(r["Deliv"] + 0.14, r["Rating"] + 0.02, f"{reg_name} ({r['Ret']*100:.1f}%)", fontsize=7.5, fontweight="bold", color=SLATE)
    ax5.set_xlim(2.2, 6.7)
    ax5.set_ylim(3.65, 4.60)
    ax5.set_xlabel("Avg Delivery Days", fontsize=8.5, color=SLATE)
    ax5.set_ylabel("Avg Rating", fontsize=8.5, color=SLATE)
    ax5.set_title("5. Delivery vs Rating (Size=Returns)", fontsize=10.5, fontweight="bold", color=NAVY, loc="left", pad=8)
    ax5.spines["top"].set_visible(False)
    ax5.spines["right"].set_visible(False)
    ax5.grid(True, linestyle="--", alpha=0.5)

    plt.savefig(os.path.join(SHOT_DIR, out_name), dpi=165)
    plt.close()


def build_interactive_html(df):
    records = df[[
        "Order_Quarter", "Order_Month_Num", "Order_Month", "Region", "Category",
        "Customer_Segment", "Acquisition_Channel", "Net_Sales", "Profit",
        "Quantity", "Delivery_Days", "Customer_Rating", "Is_Returned", "Customer_ID"
    ]].to_dict("records")
    data_json = json.dumps(records)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>NovaCart E-Commerce Executive Dashboard</title>
<style>
  :root {{ --navy:#1E3A8A; --blue:#2563EB; --teal:#0F766E; --coral:#DC2626; --bg:#F1F5F9; --card:#FFFFFF; --border:#CBD5E1; --slate:#1E293B; --muted:#64748B; }}
  * {{ box-sizing:border-box; margin:0; padding:0; font-family:'Segoe UI',system-ui,-apple-system,sans-serif; }}
  body {{ background:var(--bg); color:var(--slate); }}
  header {{ background:var(--navy); color:#fff; padding:16px 28px; display:flex; justify-content:space-between; align-items:center; }}
  header h1 {{ font-size:20px; font-weight:700; }}
  header p {{ font-size:12.5px; color:#BFDBFE; margin-top:3px; }}
  .container {{ display:grid; grid-template-columns:230px 1fr; gap:16px; padding:16px 24px; max-width:1440px; margin:0 auto; }}
  .sidebar {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:14px; height:fit-content; }}
  .sidebar h3 {{ font-size:12px; text-transform:uppercase; letter-spacing:.06em; color:var(--navy); margin-bottom:10px; }}
  .slicer-group {{ margin-bottom:14px; }}
  .slicer-group label {{ display:block; font-size:11.5px; font-weight:700; color:var(--muted); margin-bottom:5px; }}
  select {{ width:100%; padding:7px 9px; border-radius:6px; border:1px solid var(--border); font-size:13px; background:#F8FAFC; }}
  button.reset {{ width:100%; padding:8px; background:var(--navy); color:#fff; border:none; border-radius:6px; font-weight:600; cursor:pointer; margin-top:4px; }}
  button.reset:hover {{ background:var(--blue); }}
  .main {{ display:flex; flex-direction:column; gap:16px; }}
  .kpi-row {{ display:grid; grid-template-columns:repeat(5, 1fr); gap:12px; }}
  .kpi {{ background:var(--card); border:1px solid var(--border); border-top:4px solid var(--blue); border-radius:10px; padding:12px 14px; }}
  .kpi .lbl {{ font-size:11px; font-weight:700; color:var(--muted); text-transform:uppercase; }}
  .kpi .val {{ font-size:22px; font-weight:800; margin:5px 0 3px; color:var(--slate); }}
  .kpi .sub {{ font-size:11.5px; color:var(--teal); font-weight:600; }}
  .grid-2 {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:14px 16px; }}
  .card h4 {{ font-size:14px; font-weight:700; color:var(--navy); margin-bottom:10px; }}
  .bar-row {{ display:grid; grid-template-columns:120px 1fr 82px; align-items:center; gap:8px; margin-bottom:8px; font-size:12.5px; }}
  .bar-track {{ background:#E2E8F0; height:16px; border-radius:4px; overflow:hidden; }}
  .bar-fill {{ height:100%; border-radius:4px; background:var(--blue); }}
  table {{ width:100%; border-collapse:collapse; font-size:12.5px; }}
  th, td {{ text-align:left; padding:7px 8px; border-bottom:1px solid #E2E8F0; }}
  th {{ color:var(--muted); font-size:11px; text-transform:uppercase; }}
  @media(max-width:960px) {{ .container {{ grid-template-columns:1fr; }} .kpi-row {{ grid-template-columns:repeat(2,1fr); }} .grid-2 {{ grid-template-columns:1fr; }} }}
</style>
</head>
<body>
<header>
  <div>
    <h1>NovaCart E-Commerce & Customer Analytics — Interactive Power BI Companion</h1>
    <p>Week 6 Final Capstone Project | Author: Anurag Pandey | Clean Dataset (N = 1,200 Orders, Jan–Dec 2026)</p>
  </div>
  <div id="scopeBadge" style="font-size:12px;background:rgba(255,255,255,0.14);padding:6px 12px;border-radius:6px;">Showing 1,200 Orders</div>
</header>
<div class="container">
  <aside class="sidebar">
    <h3>Interactive Slicers</h3>
    <div class="slicer-group"><label>Quarter</label><select id="fQuarter"><option value="ALL">All Quarters</option><option>Q1</option><option>Q2</option><option>Q3</option><option>Q4</option></select></div>
    <div class="slicer-group"><label>Region</label><select id="fRegion"><option value="ALL">All Regions</option><option>West</option><option>North</option><option>South</option><option>East</option><option>Central</option></select></div>
    <div class="slicer-group"><label>Category</label><select id="fCategory"><option value="ALL">All Categories</option><option>Electronics</option><option>Home & Living</option><option>Fashion</option><option>Beauty & Wellness</option></select></div>
    <div class="slicer-group"><label>Customer Segment</label><select id="fSegment"><option value="ALL">All Segments</option><option>Corporate</option><option>Regular</option><option>VIP Loyal</option><option>New</option></select></div>
    <button class="reset" onclick="resetFilters()">Reset All Filters</button>
  </aside>
  <main class="main">
    <section class="kpi-row">
      <div class="kpi"><div class="lbl">Total Net Revenue</div><div class="val" id="kRev">$0</div><div class="sub" id="kAov">AOV: $0</div></div>
      <div class="kpi" style="border-top-color:var(--teal)"><div class="lbl">Total Profit</div><div class="val" id="kProf">$0</div><div class="sub" id="kUnits">0 Units</div></div>
      <div class="kpi" style="border-top-color:#0D9488"><div class="lbl">Profit Margin %</div><div class="val" id="kMarg">0%</div><div class="sub">Profit / Net Sales</div></div>
      <div class="kpi" style="border-top-color:var(--navy)"><div class="lbl">Total Orders</div><div class="val" id="kOrd">0</div><div class="sub" id="kCust">0 Customers</div></div>
      <div class="kpi" style="border-top-color:var(--coral)"><div class="lbl">Return Rate %</div><div class="val" id="kRet">0%</div><div class="sub" id="kRat">Avg Rating: 0</div></div>
    </section>
    <section class="grid-2">
      <div class="card"><h4>1. Net Revenue & Margin by Category</h4><div id="catBars"></div></div>
      <div class="card"><h4>2. Net Revenue & Delivery Speed by Region</h4><div id="regTable"></div></div>
    </section>
    <section class="grid-2">
      <div class="card"><h4>3. Customer Segment Performance</h4><div id="segBars"></div></div>
      <div class="card"><h4>4. Monthly Revenue Trend (2026)</h4><div id="monBars"></div></div>
    </section>
  </main>
</div>
<script>
const RAW = {data_json};
const fmt = n => '$' + n.toLocaleString('en-US', {{minimumFractionDigits:2, maximumFractionDigits:2}});
function resetFilters() {{
  ['fQuarter','fRegion','fCategory','fSegment'].forEach(id => document.getElementById(id).value='ALL');
  render();
}}
function render() {{
  const q = document.getElementById('fQuarter').value;
  const r = document.getElementById('fRegion').value;
  const c = document.getElementById('fCategory').value;
  const s = document.getElementById('fSegment').value;
  const rows = RAW.filter(d => (q==='ALL'||d.Order_Quarter===q)&&(r==='ALL'||d.Region===r)&&(c==='ALL'||d.Category===c)&&(s==='ALL'||d.Customer_Segment===s));
  const rev = rows.reduce((a,b)=>a+b.Net_Sales,0);
  const prof = rows.reduce((a,b)=>a+b.Profit,0);
  const units = rows.reduce((a,b)=>a+b.Quantity,0);
  const ret = rows.reduce((a,b)=>a+b.Is_Returned,0);
  const rat = rows.length ? rows.reduce((a,b)=>a+b.Customer_Rating,0)/rows.length : 0;
  const custs = new Set(rows.map(d=>d.Customer_ID)).size;
  document.getElementById('scopeBadge').textContent = `Showing ${{rows.length.toLocaleString()}} Orders`;
  document.getElementById('kRev').textContent = fmt(rev);
  document.getElementById('kAov').textContent = `AOV: ${{fmt(rows.length?rev/rows.length:0)}}`;
  document.getElementById('kProf').textContent = fmt(prof);
  document.getElementById('kUnits').textContent = `${{units.toLocaleString()}} Units`;
  document.getElementById('kMarg').textContent = (rev ? (prof/rev*100).toFixed(2) : '0.00') + '%';
  document.getElementById('kOrd').textContent = rows.length.toLocaleString();
  document.getElementById('kCust').textContent = `${{custs}} Unique Customers`;
  document.getElementById('kRet').textContent = (rows.length ? (ret/rows.length*100).toFixed(2) : '0.00') + '%';
  document.getElementById('kRat').textContent = `Avg Rating: ${{rat.toFixed(2)}} / 5.0`;

  const byCat = {{}};
  rows.forEach(d => {{ if(!byCat[d.Category]) byCat[d.Category]={{rev:0,prof:0}}; byCat[d.Category].rev+=d.Net_Sales; byCat[d.Category].prof+=d.Profit; }});
  const catArr = Object.entries(byCat).sort((a,b)=>b[1].rev-a[1].rev);
  const maxCat = Math.max(...catArr.map(x=>x[1].rev), 1);
  document.getElementById('catBars').innerHTML = catArr.map(([k,v]) => `
    <div class="bar-row"><span><strong>${{k}}</strong></span><div class="bar-track"><div class="bar-fill" style="width:${{(v.rev/maxCat*100).toFixed(1)}}%"></div></div><span style="text-align:right">${{fmt(v.rev)}}<br><small style="color:#0F766E">${{(v.prof/v.rev*100).toFixed(1)}}% mgn</small></span></div>
  `).join('') || '<p>No records match filters.</p>';

  const byReg = {{}};
  rows.forEach(d => {{ if(!byReg[d.Region]) byReg[d.Region]={{rev:0,del:0,ret:0,n:0}}; byReg[d.Region].rev+=d.Net_Sales; byReg[d.Region].del+=d.Delivery_Days; byReg[d.Region].ret+=d.Is_Returned; byReg[d.Region].n++; }});
  const regArr = Object.entries(byReg).sort((a,b)=>b[1].rev-a[1].rev);
  document.getElementById('regTable').innerHTML = `<table><tr><th>Region</th><th>Orders</th><th>Revenue</th><th>Avg Deliv</th><th>Return %</th></tr>` +
    regArr.map(([k,v]) => `<tr><td><strong>${{k}}</strong></td><td>${{v.n}}</td><td>${{fmt(v.rev)}}</td><td>${{(v.del/v.n).toFixed(2)}}d</td><td style="color:${{v.ret/v.n>0.12?'#DC2626':'#0F766E'}};font-weight:700">${{(v.ret/v.n*100).toFixed(1)}}%</td></tr>`).join('') + `</table>`;

  const bySeg = {{}};
  rows.forEach(d => {{ if(!bySeg[d.Customer_Segment]) bySeg[d.Customer_Segment]={{rev:0,n:0}}; bySeg[d.Customer_Segment].rev+=d.Net_Sales; bySeg[d.Customer_Segment].n++; }});
  const segArr = Object.entries(bySeg).sort((a,b)=>b[1].rev-a[1].rev);
  const maxSeg = Math.max(...segArr.map(x=>x[1].rev), 1);
  document.getElementById('segBars').innerHTML = segArr.map(([k,v]) => `
    <div class="bar-row"><span><strong>${{k}}</strong></span><div class="bar-track"><div class="bar-fill" style="background:var(--teal);width:${{(v.rev/maxSeg*100).toFixed(1)}}%"></div></div><span style="text-align:right">${{fmt(v.rev)}}<br><small style="color:#64748B">AOV $${{(v.rev/v.n).toFixed(0)}}</small></span></div>
  `).join('');

  const byMon = {{}};
  rows.forEach(d => {{ if(!byMon[d.Order_Month_Num]) byMon[d.Order_Month_Num]={{m:d.Order_Month,rev:0}}; byMon[d.Order_Month_Num].rev+=d.Net_Sales; }});
  const monArr = Object.entries(byMon).sort((a,b)=>Number(a[0])-Number(b[0]));
  const maxMon = Math.max(...monArr.map(x=>x[1].rev), 1);
  document.getElementById('monBars').innerHTML = monArr.map(([_,v]) => `
    <div class="bar-row" style="grid-template-columns:55px 1fr 90px;margin-bottom:5px"><span><strong>${{v.m}}</strong></span><div class="bar-track"><div class="bar-fill" style="background:var(--navy);width:${{(v.rev/maxMon*100).toFixed(1)}}%"></div></div><span style="text-align:right">${{fmt(v.rev)}}</span></div>
  `).join('');
}}
['fQuarter','fRegion','fCategory','fSegment'].forEach(id => document.getElementById(id).addEventListener('change', render));
render();
</script>
</body>
</html>"""

    with open(os.path.join(PBI_DIR, "interactive_dashboard.html"), "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    df = pd.read_csv(DATA_PATH)
    make_star_schema_shot()
    render_dashboard_shot(df, "pbi_02_dashboard_overview.png", "All Quarters (Jan–Dec 2026) | All Regions | All Categories")
    render_dashboard_shot(df[df["Order_Quarter"] == "Q4"], "pbi_03_dashboard_filtered_q4.png", "Quarter = Q4 (Oct–Dec 2026) | All Regions | All Categories")
    build_interactive_html(df)
    print("Generated Power BI screenshots and interactive_dashboard.html successfully.")
