import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "dataset", "ecommerce_orders_clean.csv")
VIS_DIR = os.path.join(BASE_DIR, "visualizations")
os.makedirs(VIS_DIR, exist_ok=True)

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Calibri"]
plt.rcParams["axes.edgecolor"] = "#CBD5E1"
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["text.parse_math"] = False

NAVY = "#1E3A8A"
BLUE = "#2563EB"
TEAL = "#0F766E"
AMBER = "#D97706"
CORAL = "#DC2626"
SLATE = "#334155"
MUTED = "#64748B"
GRID = "#E2E8F0"


def style_ax(ax, grid_axis="y"):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis=grid_axis, linestyle="--", alpha=0.6, color=GRID)
    ax.set_axisbelow(True)


def chart_1_monthly_trend(df):
    monthly = (
        df.groupby(["Order_Month_Num", "Order_Month"])
        .agg(Revenue=("Net_Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order_ID", "count"))
        .reset_index()
        .sort_values("Order_Month_Num")
    )

    fig, (ax_top, ax_bot) = plt.subplots(
        2, 1, figsize=(11.5, 6.4), dpi=180, sharex=True,
        gridspec_kw={"height_ratios": [2.2, 1.0], "hspace": 0.14}
    )
    fig.patch.set_facecolor("white")

    x = np.arange(len(monthly))
    style_ax(ax_top, "y")
    ax_top.axvspan(8.5, 11.5, color="#FEF3C7", alpha=0.4, zorder=0)
    ax_top.plot(x, monthly["Revenue"] / 1000, color=NAVY, marker="o", linewidth=2.6, markersize=7, label="Net Revenue ($K)")
    ax_top.plot(x, monthly["Profit"] / 1000, color=TEAL, marker="s", linewidth=2.2, markersize=6, linestyle="--", label="Net Profit ($K)")
    ax_top.set_ylabel("Amount ($ Thousands)", color=NAVY, fontsize=10, fontweight="bold")
    ax_top.set_ylim(0, 58)

    for xi, rev, prof in zip(x, monthly["Revenue"] / 1000, monthly["Profit"] / 1000):
        ax_top.text(xi, rev + 1.8, f"${rev:.1f}K", ha="center", va="bottom", fontsize=8.3, color=NAVY, fontweight="bold")
        ax_top.text(xi, prof - 3.3, f"${prof:.1f}K", ha="center", va="top", fontsize=7.6, color=TEAL, fontweight="bold")

    ax_top.annotate(
        "Q4 Festive Peak:\n$121.4K Revenue (32.0% of Annual)",
        xy=(10.9, 43.8), xytext=(5.2, 47.0),
        arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.4),
        fontsize=9, fontweight="bold", color="#92400E",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFBEB", edgecolor=AMBER, lw=1)
    )
    ax_top.legend(loc="upper left", frameon=True, facecolor="white", edgecolor=GRID, fontsize=9)
    ax_top.set_title("Monthly Net Revenue, Profit & Order Volume Trend (Jan–Dec 2026)", fontsize=14, fontweight="bold", color=NAVY, pad=12, loc="left")

    style_ax(ax_bot, "y")
    ax_bot.axvspan(8.5, 11.5, color="#FEF3C7", alpha=0.4, zorder=0)
    bars = ax_bot.bar(x, monthly["Orders"], width=0.52, color=BLUE, alpha=0.85, label="Order Volume")
    ax_bot.set_ylabel("Orders", color=SLATE, fontsize=10, fontweight="bold")
    ax_bot.set_ylim(0, 168)
    for b, val in zip(bars, monthly["Orders"]):
        ax_bot.text(b.get_x() + b.get_width() / 2, val + 4, f"{int(val)}", ha="center", va="bottom", fontsize=8.5, color=NAVY, fontweight="bold")

    ax_bot.set_xticks(x)
    ax_bot.set_xticklabels(monthly["Order_Month"], fontsize=10, color=SLATE, fontweight="bold")
    fig.text(0.08, 0.015, "Source: NovaCart Clean Dataset (N = 1,200 Orders) | Strong H2 growth culminating in December peak ($43.8K revenue, 135 orders).", fontsize=8.5, color=MUTED)
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    plt.savefig(os.path.join(VIS_DIR, "01_monthly_revenue_profit_trend.png"), dpi=180)
    plt.close()


def chart_2_category_performance(df):
    cat = (
        df.groupby("Category")
        .agg(Revenue=("Net_Sales", "sum"), Profit=("Profit", "sum"), Return_Rate=("Is_Returned", "mean"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    cat["Margin_Pct"] = (cat["Profit"] / cat["Revenue"]) * 100
    cat["Return_Rate"] = cat["Return_Rate"] * 100

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.4), dpi=180)
    fig.patch.set_facecolor("white")

    x = np.arange(len(cat))
    w = 0.36
    style_ax(ax1, "y")
    b1 = ax1.bar(x - w / 2, cat["Revenue"] / 1000, width=w, color=BLUE, label="Net Revenue ($K)")
    b2 = ax1.bar(x + w / 2, cat["Profit"] / 1000, width=w, color=TEAL, label="Total Profit ($K)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(cat["Category"], fontsize=9.5, color=SLATE, fontweight="bold", rotation=10)
    ax1.set_ylabel("Amount ($ Thousands)", fontsize=10, color=SLATE, fontweight="bold")
    ax1.set_ylim(0, 195)
    ax1.set_title("Revenue vs. Profit by Product Category", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax1.legend(frameon=True, facecolor="white", edgecolor=GRID, fontsize=9)
    for b in b1:
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 2.5, f"${b.get_height():.1f}K", ha="center", va="bottom", fontsize=8.3, color=NAVY, fontweight="bold")
    for b in b2:
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 2.5, f"${b.get_height():.1f}K", ha="center", va="bottom", fontsize=8.3, color=TEAL, fontweight="bold")

    style_ax(ax2, "y")
    b3 = ax2.bar(x - w / 2, cat["Margin_Pct"], width=w, color="#0D9488", label="Profit Margin (%)")
    b4 = ax2.bar(x + w / 2, cat["Return_Rate"], width=w, color=CORAL, label="Return Rate (%)")
    ax2.set_xticks(x)
    ax2.set_xticklabels(cat["Category"], fontsize=9.5, color=SLATE, fontweight="bold", rotation=10)
    ax2.set_ylabel("Percentage (%)", fontsize=10, color=SLATE, fontweight="bold")
    ax2.set_ylim(0, 72)
    ax2.set_title("Profit Margin % vs. Return Rate % by Category", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    ax2.legend(frameon=True, facecolor="white", edgecolor=GRID, fontsize=9)
    for b in b3:
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.2, f"{b.get_height():.1f}%", ha="center", va="bottom", fontsize=8.3, color=TEAL, fontweight="bold")
    for b in b4:
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.2, f"{b.get_height():.1f}%", ha="center", va="bottom", fontsize=8.3, color=CORAL, fontweight="bold")

    fig.suptitle("Category Profitability & Quality Diagnostic: Volume vs. Margin Trade-Off", fontsize=14, fontweight="bold", color=NAVY, y=0.98)
    fig.text(0.05, 0.015, "Insight: Electronics leads revenue ($168.8K) at 23.1% margin; Home & Living delivers top profit ($41.2K); Fashion suffers 20.1% returns.", fontsize=8.5, color=MUTED)
    plt.tight_layout(rect=[0, 0.04, 1, 0.94])
    plt.savefig(os.path.join(VIS_DIR, "02_category_revenue_profit_margin.png"), dpi=180)
    plt.close()


def chart_3_segment_and_channel(df):
    seg = (
        df.groupby("Customer_Segment")
        .agg(Revenue=("Net_Sales", "sum"), AOV=("Net_Sales", "mean"), Return_Rate=("Is_Returned", "mean"))
        .reset_index()
        .sort_values("Revenue", ascending=True)
    )
    chan = (
        df.groupby("Acquisition_Channel")
        .agg(Revenue=("Net_Sales", "sum"), Profit=("Profit", "sum"), Return_Rate=("Is_Returned", "mean"))
        .reset_index()
        .sort_values("Revenue", ascending=False)
    )
    chan["Margin_Pct"] = (chan["Profit"] / chan["Revenue"]) * 100
    chan["Return_Rate"] = chan["Return_Rate"] * 100

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.4), dpi=180)
    fig.patch.set_facecolor("white")

    style_ax(ax1, "x")
    colors_seg = ["#94A3B8", "#60A5FA", "#2563EB", "#1E3A8A"]
    bars = ax1.barh(seg["Customer_Segment"], seg["Revenue"] / 1000, color=colors_seg, height=0.52)
    ax1.set_xlim(0, 185)
    ax1.set_xlabel("Net Revenue ($ Thousands)", fontsize=10, color=SLATE, fontweight="bold")
    ax1.set_title("Customer Segment Revenue & Average Order Value", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    for b, (_, r) in zip(bars, seg.iterrows()):
        ax1.text(b.get_width() + 2, b.get_y() + b.get_height() / 2, f"${r['Revenue']/1000:.1f}K  (AOV: ${r['AOV']:.0f})", va="center", fontsize=8.8, color=SLATE, fontweight="bold")

    style_ax(ax2, "y")
    x = np.arange(len(chan))
    b_rev = ax2.bar(x, chan["Revenue"] / 1000, width=0.52, color=[NAVY, TEAL, BLUE, AMBER])
    ax2.set_xticks(x)
    ax2.set_xticklabels(chan["Acquisition_Channel"], fontsize=9.2, color=SLATE, fontweight="bold", rotation=10)
    ax2.set_ylabel("Net Revenue ($ Thousands)", fontsize=10, color=SLATE, fontweight="bold")
    ax2.set_ylim(0, 165)
    ax2.set_title("Acquisition Channel Revenue, Margin & Return Rate", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    for b, (_, r) in zip(b_rev, chan.iterrows()):
        ax2.text(
            b.get_x() + b.get_width() / 2,
            b.get_height() + 2.5,
            f"${r['Revenue']/1000:.1f}K\nMargin: {r['Margin_Pct']:.1f}%\nRet: {r['Return_Rate']:.1f}%",
            ha="center", va="bottom", fontsize=8, color=SLATE, fontweight="bold"
        )

    fig.suptitle("Customer Segment Value & Marketing Channel Efficiency", fontsize=14, fontweight="bold", color=NAVY, y=0.98)
    fig.text(0.05, 0.015, "Insight: Corporate drives 34.6% of revenue ($574 AOV). Referral & Email achieve 36.5%–37.5% margins vs. Paid Social at 30.2% margin & 12.9% returns.", fontsize=8.5, color=MUTED)
    plt.tight_layout(rect=[0, 0.04, 1, 0.94])
    plt.savefig(os.path.join(VIS_DIR, "03_customer_segment_channel_analysis.png"), dpi=180)
    plt.close()


def chart_4_correlation_heatmap(df):
    cols = ["Quantity", "Unit_Price", "Discount_Pct", "Net_Sales", "Profit", "Profit_Margin_Pct", "Delivery_Days", "Customer_Rating", "Is_Returned"]
    labels = ["Quantity", "Unit Price", "Discount %", "Net Sales", "Profit", "Margin %", "Delivery Days", "Rating", "Returned"]
    corr = df[cols].corr()

    fig, ax = plt.subplots(figsize=(10.2, 7.2), dpi=180)
    fig.patch.set_facecolor("white")
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
    sns.heatmap(
        corr, mask=mask, annot=True, fmt=".2f", cmap="RdBu_r", center=0,
        vmin=-0.8, vmax=1.0, linewidths=0.8, linecolor="white",
        xticklabels=labels, yticklabels=labels,
        cbar_kws={"shrink": 0.82, "label": "Pearson Correlation (r)"},
        annot_kws={"size": 9, "weight": "bold"}, ax=ax
    )
    ax.set_title("Correlation Matrix of Financial, Operational & Customer Metrics", fontsize=13.5, fontweight="bold", color=NAVY, pad=14)
    plt.xticks(rotation=30, ha="right", fontsize=9.5, color=SLATE)
    plt.yticks(rotation=0, fontsize=9.5, color=SLATE)
    fig.text(0.05, 0.015, "Key Findings: Delivery Days strongly hurts Customer Rating (r = -0.59); Returns strongly lower Rating (r = -0.54); Discounts erode Margin (r = -0.38).", fontsize=8.5, color=MUTED)
    plt.tight_layout(rect=[0, 0.04, 1, 1])
    plt.savefig(os.path.join(VIS_DIR, "04_correlation_heatmap.png"), dpi=180)
    plt.close()


def chart_5_delivery_impact(df):
    reg = (
        df.groupby("Region")
        .agg(Avg_Delivery=("Delivery_Days", "mean"), Avg_Rating=("Customer_Rating", "mean"), Return_Rate=("Is_Returned", "mean"))
        .reset_index()
        .sort_values("Avg_Delivery")
    )
    tier_order = ["Express (1-2d)", "Standard (3-4d)", "Slow (5+d)"]
    tier = (
        df.groupby("Delivery_Tier")
        .agg(Avg_Rating=("Customer_Rating", "mean"), Return_Rate=("Is_Returned", "mean"), Orders=("Order_ID", "count"))
        .reindex(tier_order)
        .reset_index()
    )
    tier["Return_Rate"] = tier["Return_Rate"] * 100

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.4), dpi=180)
    fig.patch.set_facecolor("white")

    style_ax(ax1, "y")
    x1 = np.arange(len(reg))
    bars = ax1.bar(x1, reg["Avg_Delivery"], width=0.52, color=[TEAL, TEAL, BLUE, AMBER, CORAL])
    ax1.set_xticks(x1)
    ax1.set_xticklabels(reg["Region"], fontsize=10, color=SLATE, fontweight="bold")
    ax1.set_ylabel("Average Delivery Days", fontsize=10, color=SLATE, fontweight="bold")
    ax1.set_ylim(0, 7.2)
    ax1.set_title("Regional Delivery Speed vs. Avg Customer Rating", fontsize=12, fontweight="bold", color=NAVY, pad=10)
    for b, (_, r) in zip(bars, reg.iterrows()):
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.15, f"{r['Avg_Delivery']:.2f}d\n({r['Avg_Rating']:.2f}★)", ha="center", va="bottom", fontsize=8.5, color=SLATE, fontweight="bold")

    style_ax(ax2, "y")
    x2 = np.arange(len(tier))
    b_ret = ax2.bar(x2 - 0.18, tier["Return_Rate"], width=0.36, color=CORAL, label="Return Rate (%)")
    ax2.set_ylabel("Return Rate (%)", fontsize=10, color=CORAL, fontweight="bold")
    ax2.set_ylim(0, 22)
    ax2.set_xticks(x2)
    ax2.set_xticklabels(tier["Delivery_Tier"], fontsize=9.8, color=SLATE, fontweight="bold")
    ax2.set_title("Delivery Tier Impact on Return Rate & Rating", fontsize=12, fontweight="bold", color=NAVY, pad=10)

    ax2_r = ax2.twinx()
    ax2_r.spines["top"].set_visible(False)
    ax2_r.spines["left"].set_visible(False)
    b_rat = ax2_r.bar(x2 + 0.18, tier["Avg_Rating"], width=0.36, color=NAVY, label="Avg Rating (1–5)")
    ax2_r.set_ylabel("Avg Customer Rating", fontsize=10, color=NAVY, fontweight="bold")
    ax2_r.set_ylim(0, 5.6)

    for b in b_ret:
        ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.4, f"{b.get_height():.1f}%", ha="center", va="bottom", fontsize=8.5, color=CORAL, fontweight="bold")
    for b in b_rat:
        ax2_r.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.1, f"{b.get_height():.2f}", ha="center", va="bottom", fontsize=8.5, color=NAVY, fontweight="bold")

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper left", frameon=True, facecolor="white", edgecolor=GRID, fontsize=8.8)

    fig.suptitle("Logistics Bottleneck Diagnostic: Slow Delivery Drives Dissatisfaction & Returns", fontsize=14, fontweight="bold", color=NAVY, y=0.98)
    fig.text(0.05, 0.015, "Insight: Central region averages 5.88 delivery days (3.86 rating, 17.6% returns); Slow (5+d) orders double return rates from 8.4% to 16.7%.", fontsize=8.5, color=MUTED)
    plt.tight_layout(rect=[0, 0.04, 1, 0.94])
    plt.savefig(os.path.join(VIS_DIR, "05_delivery_days_vs_rating_returns.png"), dpi=180)
    plt.close()


def chart_6_discount_and_outliers(df):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.5, 5.4), dpi=180)
    fig.patch.set_facecolor("white")

    # Left: Net Sales Boxplot by Customer Segment showing IQR upper threshold
    style_ax(ax1, "y")
    order_seg = ["Corporate", "Regular", "New", "VIP Loyal"]
    sns.boxplot(
        data=df, x="Customer_Segment", y="Net_Sales", hue="Customer_Segment", order=order_seg,
        hue_order=order_seg, palette=["#1E3A8A", "#2563EB", "#60A5FA", "#0F766E"],
        width=0.5, fliersize=4, legend=False, ax=ax1
    )
    q1, q3 = df["Net_Sales"].quantile(0.25), df["Net_Sales"].quantile(0.75)
    upper_iqr = q3 + 1.5 * (q3 - q1)
    ax1.axhline(upper_iqr, color=CORAL, linestyle="--", linewidth=1.4, label=f"Global IQR Upper Fence (${upper_iqr:.0f})")
    ax1.set_ylim(0, 3200)
    ax1.set_xlabel("Customer Segment", fontsize=10, color=SLATE, fontweight="bold")
    ax1.set_ylabel("Net Sales per Order ($)", fontsize=10, color=SLATE, fontweight="bold")
    ax1.set_title("Order Value Distribution & Outlier Analysis (Zoom < $3.2K)", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)
    ax1.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=GRID, fontsize=8.5)

    # Right: Profit Margin % by Discount Tier
    style_ax(ax2, "y")
    disc_grp = (
        df.groupby("Discount_Pct")
        .agg(Margin=("Profit_Margin_Pct", "mean"), Return_Rate=("Is_Returned", "mean"), Orders=("Order_ID", "count"))
        .reset_index()
        .sort_values("Discount_Pct")
    )
    ax2.plot(disc_grp["Discount_Pct"], disc_grp["Margin"], color=TEAL, marker="o", linewidth=2.5, markersize=7, label="Avg Profit Margin (%)")
    ax2.set_xlabel("Discount Percentage (%)", fontsize=10, color=SLATE, fontweight="bold")
    ax2.set_ylabel("Average Profit Margin (%)", fontsize=10, color=TEAL, fontweight="bold")
    ax2.set_ylim(20, 55)
    ax2.set_title("Discount Erosion: Margin % vs. Return Rate %", fontsize=11.5, fontweight="bold", color=NAVY, pad=10)

    for _, r in disc_grp.iterrows():
        offset = -2.4 if r["Discount_Pct"] >= 20 else 1.2
        va = "top" if r["Discount_Pct"] >= 20 else "bottom"
        ax2.text(r["Discount_Pct"], r["Margin"] + offset, f"{r['Margin']:.1f}%", ha="center", va=va, fontsize=8.3, color=TEAL, fontweight="bold")

    ax2_r = ax2.twinx()
    ax2_r.spines["top"].set_visible(False)
    ax2_r.spines["left"].set_visible(False)
    ax2_r.plot(disc_grp["Discount_Pct"], disc_grp["Return_Rate"] * 100, color=CORAL, marker="s", linestyle="--", linewidth=2.2, markersize=6, label="Return Rate (%)")
    ax2_r.set_ylabel("Return Rate (%)", fontsize=10, color=CORAL, fontweight="bold")
    ax2_r.set_ylim(0, 28)

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="lower left", frameon=True, facecolor="white", edgecolor=GRID, fontsize=8.5)

    fig.suptitle("Statistical Outlier Analysis & Promotional Discount Trade-Off", fontsize=14, fontweight="bold", color=NAVY, y=0.98)
    fig.text(0.05, 0.015, "Insight: 103 Net Sales IQR outliers (>$701.11) are valid Corporate/Electronics bulk orders (max $8,846). Discounts >=25% cut margin to ~29% & spike returns.", fontsize=8.3, color=MUTED)
    plt.tight_layout(rect=[0, 0.04, 1, 0.94])
    plt.savefig(os.path.join(VIS_DIR, "06_discount_margin_and_outliers.png"), dpi=180)
    plt.close()


if __name__ == "__main__":
    df = pd.read_csv(DATA_PATH)
    chart_1_monthly_trend(df)
    chart_2_category_performance(df)
    chart_3_segment_and_channel(df)
    chart_4_correlation_heatmap(df)
    chart_5_delivery_impact(df)
    chart_6_discount_and_outliers(df)
    print("Generated 6 visualization PNGs in visualizations/ successfully.")
