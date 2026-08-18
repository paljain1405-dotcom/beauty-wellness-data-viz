"""
make_charts.py
Builds the six visualizations used in the Week 2 report from
beauty_wellness_data.csv.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

import matplotlib.dates as mdates

sns.set_theme(style="whitegrid", context="talk")
CATEGORY_ORDER = ["Skincare", "Haircare", "Makeup", "Fragrance", "Wellness & Self-Care"]
COLOR_MAP = dict(zip(CATEGORY_ORDER, ["#5A189A", "#9D4EDD", "#E0AAFF", "#C77DFF", "#FF9E9E"]))
PALETTE = [COLOR_MAP[c] for c in CATEGORY_ORDER]

df = pd.read_csv("beauty_wellness_data.csv", parse_dates=["date"])
df["category"] = pd.Categorical(df["category"], categories=CATEGORY_ORDER, ordered=True)

# ---------------------------------------------------------------
# 1. Line plot: monthly revenue trend by category
# ---------------------------------------------------------------
monthly_cat = df.groupby(["date", "category"], observed=True)["revenue_000s"].sum().reset_index()
fig, ax = plt.subplots(figsize=(11, 6))
for cat in CATEGORY_ORDER:
    sub = monthly_cat[monthly_cat["category"] == cat]
    ax.plot(sub["date"], sub["revenue_000s"], label=cat, color=COLOR_MAP[cat], linewidth=2.5)
ax.set_title("Monthly Revenue Trend by Category (2024–2025)", fontsize=16, weight="bold")
ax.set_xlabel("Month")
ax.set_ylabel("Revenue ($000s)")
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
ax.legend(title="Category", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig("charts/01_revenue_trend.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 2. Bar chart: total 2025 revenue by category
# ---------------------------------------------------------------
rev_2025 = df[df["date"].dt.year == 2025].groupby("category", observed=True)["revenue_000s"].sum().sort_values(ascending=False)
plt.figure(figsize=(10, 6))
bars = plt.bar(rev_2025.index, rev_2025.values, color=[COLOR_MAP[c] for c in rev_2025.index])
plt.title("Total 2025 Revenue by Category", fontsize=16, weight="bold")
plt.ylabel("Revenue ($000s)")
plt.xticks(rotation=20, ha="right")
for b in bars:
    plt.text(b.get_x() + b.get_width()/2, b.get_height() + 40,
              f"${b.get_height():,.0f}K", ha="center", fontsize=11)
plt.tight_layout()
plt.savefig("charts/02_revenue_by_category_2025.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 3. Heatmap: avg monthly revenue by category x region (2025)
# ---------------------------------------------------------------
pivot = df[df["date"].dt.year == 2025].pivot_table(
    index="category", columns="region", values="revenue_000s", aggfunc="mean", observed=True
).reindex(CATEGORY_ORDER)
plt.figure(figsize=(9, 6))
sns.heatmap(pivot, annot=True, fmt=".0f", cmap="RdPu", cbar_kws={"label": "Avg Monthly Revenue ($000s)"})
plt.title("Average Monthly Revenue: Category × Region (2025)", fontsize=15, weight="bold")
plt.ylabel("")
plt.xlabel("")
plt.tight_layout()
plt.savefig("charts/03_heatmap_category_region.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 4. Scatter: marketing spend vs revenue, sized by engagement
# ---------------------------------------------------------------
monthly_summary = df.groupby(["date", "category"], observed=True).agg(
    revenue=("revenue_000s", "sum"),
    spend=("marketing_spend_000s", "sum"),
    engagement=("social_engagement_index", "sum"),
).reset_index()

plt.figure(figsize=(10, 6.5))
for cat in CATEGORY_ORDER:
    sub = monthly_summary[monthly_summary["category"] == cat]
    plt.scatter(sub["spend"], sub["revenue"], s=sub["engagement"]/8,
                alpha=0.6, color=COLOR_MAP[cat], label=cat, edgecolor="white")
plt.title("Marketing Spend vs. Revenue\n(bubble size = social engagement)", fontsize=15, weight="bold")
plt.xlabel("Monthly Marketing Spend ($000s)")
plt.ylabel("Monthly Revenue ($000s)")
plt.legend(title="Category", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig("charts/04_spend_vs_revenue.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 5. Bar chart: customer satisfaction by category
# ---------------------------------------------------------------
sat = df.groupby("category", observed=True)["customer_satisfaction"].mean().sort_values(ascending=False)
plt.figure(figsize=(10, 6))
bars = plt.barh(sat.index, sat.values, color=[COLOR_MAP[c] for c in sat.index])
plt.title("Average Customer Satisfaction by Category (1–5 scale)", fontsize=15, weight="bold")
plt.xlabel("Avg. Satisfaction Score")
plt.xlim(3.5, 5)
for b in bars:
    plt.text(b.get_width() + 0.02, b.get_y() + b.get_height()/2, f"{b.get_width():.2f}",
              va="center", fontsize=11)
plt.tight_layout()
plt.savefig("charts/05_satisfaction_by_category.png", dpi=150)
plt.close()

# ---------------------------------------------------------------
# 6. Stacked area: category revenue share of total, over time
# ---------------------------------------------------------------
share = df.groupby(["date", "category"], observed=True)["revenue_000s"].sum().unstack()[CATEGORY_ORDER]
share_pct = share.div(share.sum(axis=1), axis=0) * 100
fig, ax = plt.subplots(figsize=(11, 6))
ax.stackplot(share_pct.index, [share_pct[c] for c in share_pct.columns],
             labels=share_pct.columns, colors=[COLOR_MAP[c] for c in share_pct.columns], alpha=0.9)
ax.set_title("Category Share of Total Revenue Over Time", fontsize=16, weight="bold")
ax.set_ylabel("% of Total Monthly Revenue")
ax.set_xlabel("Month")
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1), title="Category")
plt.tight_layout()
plt.savefig("charts/06_revenue_share_stacked.png", dpi=150)
plt.close()

print("All 6 charts saved to charts/")
