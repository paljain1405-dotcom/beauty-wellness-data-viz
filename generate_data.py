"""
generate_data.py
Simulates 24 months (2024-01 to 2025-12) of beauty & wellness retail data
across 5 product categories and 4 US regions, styled after patterns
reported in industry sources (Statista, McKinsey State of Beauty,
NielsenIQ) for skincare-led growth, clean-beauty premiumization, and
wellness/self-care category expansion.
"""

import numpy as np
import pandas as pd

np.random.seed(42)

months = pd.date_range("2024-01-01", "2025-12-01", freq="MS")
categories = ["Skincare", "Haircare", "Makeup", "Fragrance", "Wellness & Self-Care"]
regions = ["Northeast", "Midwest", "South", "West"]

# Base monthly revenue (in $000s) and growth trend per category
base_revenue = {
    "Skincare": 420,
    "Haircare": 260,
    "Makeup": 300,
    "Fragrance": 150,
    "Wellness & Self-Care": 90,
}
monthly_growth = {
    "Skincare": 0.018,             # strong sustained growth
    "Haircare": 0.006,
    "Makeup": -0.002,              # slight softness
    "Fragrance": 0.004,
    "Wellness & Self-Care": 0.035, # fastest-growing category
}
region_share = {"Northeast": 0.29, "Midwest": 0.19, "South": 0.31, "West": 0.21}

rows = []
for cat in categories:
    rev = base_revenue[cat]
    for i, m in enumerate(months):
        # seasonal bump: Nov/Dec (holiday) and May (Mother's Day/self-care push)
        seasonal = 1.0
        if m.month in (11, 12):
            seasonal = 1.28
        elif m.month == 5:
            seasonal = 1.12
        elif m.month in (1, 2):
            seasonal = 0.90

        rev = rev * (1 + monthly_growth[cat]) 
        noise = np.random.normal(1, 0.05)
        month_total = rev * seasonal * noise

        marketing_spend = month_total * np.random.uniform(0.08, 0.15)
        social_engagement = (
            month_total * np.random.uniform(1.8, 3.2) * (1.15 if cat in ["Skincare", "Wellness & Self-Care"] else 1.0)
        )
        satisfaction = np.clip(
            np.random.normal(
                4.35 if cat in ["Skincare", "Wellness & Self-Care"] else 4.05, 0.15
            ),
            3.0, 5.0,
        )

        for region in regions:
            r_rev = month_total * region_share[region] * np.random.normal(1, 0.04)
            rows.append({
                "date": m,
                "category": cat,
                "region": region,
                "revenue_000s": round(r_rev, 2),
                "marketing_spend_000s": round(marketing_spend * region_share[region], 2),
                "social_engagement_index": round(social_engagement * region_share[region], 1),
                "customer_satisfaction": round(satisfaction + np.random.normal(0, 0.05), 2),
            })

df = pd.DataFrame(rows)
df.to_csv("beauty_wellness_data.csv", index=False)
print(df.shape)
print(df.head())
