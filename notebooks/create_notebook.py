#!/usr/bin/env python3
"""
Generate analysis.ipynb — run this script once to create the notebook.
Usage: python notebooks/create_notebook.py
"""

import json, pathlib

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.10.0"}
    },
    "cells": []
}

def md(source):
    return {"cell_type": "markdown", "metadata": {}, "source": source.strip(), "id": "md"+str(hash(source))[-6:]}

def code(source):
    return {"cell_type": "code", "metadata": {}, "source": source.strip(),
            "outputs": [], "execution_count": None, "id": "cd"+str(hash(source))[-6:]}

cells = [
    md("""# 🏭 Warehouse Optimization — Amazon Case Study
## Complete EDA & Optimisation Walkthrough

**Author:** Portfolio Project | **Dataset:** 1,243 warehouse picks across 500 orders  
**Goal:** Identify inefficiencies and simulate optimisation strategies to reduce pick time.

---"""),

    md("## 1 · Setup & Imports"),
    code("""import sys, warnings
sys.path.insert(0, '..')
warnings.filterwarnings('ignore')

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

print("✅ All libraries loaded")"""),

    md("## 2 · Load & Clean Data"),
    code("""from src.data_cleaning import load_data, inspect_data, clean_data

df_raw = load_data('data/merged_dataset.csv')
inspect_data(df_raw)"""),
    code("""df = clean_data(df_raw)
df.head()"""),
    code("""print("Dataset shape:", df.shape)
print("\\nColumn summary:")
df.describe(include='all').T[['count','mean','std','min','max']]"""),

    md("## 3 · Exploratory Data Analysis"),
    md("### 3.1 · Picking Time Distribution"),
    code("""from src.eda import plot_pick_time_distribution
plot_pick_time_distribution(df)
plt.show()

print(f"Mean pick time:   {df['pick_time'].mean():.2f}s")
print(f"Median pick time: {df['pick_time'].median():.2f}s")
print(f"Std dev:          {df['pick_time'].std():.2f}s")"""),

    md("### 3.2 · Zone Efficiency Analysis"),
    code("""from src.eda import plot_zone_efficiency
plot_zone_efficiency(df)
plt.show()

zone_stats = df.groupby('zone', observed=True).agg(
    avg_pick_time=('pick_time','mean'),
    avg_distance=('distance','mean'),
    total_picks=('order_id','count')
).round(2)
print(zone_stats.sort_values('avg_pick_time', ascending=False))"""),

    md("### 3.3 · Location-Level Bottlenecks"),
    code("""from src.eda import plot_location_performance
plot_location_performance(df)
plt.show()

slowest = df.groupby('location_id')['pick_time'].mean().nlargest(5)
print("Top 5 Slowest Locations:")
print(slowest.round(2))"""),

    md("### 3.4 · Zone × Category Heatmap"),
    code("""from src.eda import plot_category_zone_heatmap
plot_category_zone_heatmap(df)
plt.show()"""),

    md("### 3.5 · Distance vs Pick Time"),
    code("""from src.eda import plot_distance_vs_picktime
plot_distance_vs_picktime(df)
plt.show()

corr = df['distance'].corr(df['pick_time'])
print(f"Pearson correlation (distance ↔ pick_time): {corr:.3f}")"""),

    md("### 3.6 · Weight Impact"),
    code("""from src.eda import plot_weight_impact
plot_weight_impact(df)
plt.show()"""),

    md("### 3.7 · Warehouse Floor Heatmap"),
    code("""from src.eda import plot_warehouse_heatmap
plot_warehouse_heatmap(df)
plt.show()"""),

    md("### 3.8 · Order Size Analysis"),
    code("""from src.eda import plot_order_size
plot_order_size(df)
plt.show()"""),

    md("## 4 · Business Insights Summary"),
    code("""insights = {
    "1. Primary bottleneck zone": df.groupby('zone', observed=True)['pick_time'].mean().idxmax(),
    "2. Worst category × zone combo": df.groupby(['zone','category'], observed=True)['pick_time'].mean().idxmax(),
    "3. Slowest location ID": df.groupby('location_id')['pick_time'].mean().idxmax(),
    "4. Distance-picktime correlation": round(df['distance'].corr(df['pick_time']), 3),
    "5. % picks in top-20% products": f"{(df['product_id'].isin(df['product_id'].value_counts().head(20).index).sum() / len(df) * 100):.1f}%",
}

for k, v in insights.items():
    print(f"  {k}: {v}")"""),

    md("## 5 · SQL Analysis (via sqlite3)"),
    code("""import sqlite3

conn = sqlite3.connect(':memory:')
df.to_sql('warehouse_picks', conn, if_exists='replace', index=False)

# Slowest zones
result = pd.read_sql_query(\"\"\"
    SELECT zone,
           COUNT(*) AS picks,
           ROUND(AVG(pick_time), 2) AS avg_pick_time,
           ROUND(AVG(distance), 2)  AS avg_distance
    FROM warehouse_picks
    GROUP BY zone
    ORDER BY avg_pick_time DESC
\"\"\", conn)
print("Slowest Zones:")
print(result)"""),
    code("""# Top 10 slowest locations
result2 = pd.read_sql_query(\"\"\"
    SELECT location_id, COUNT(*) AS picks,
           ROUND(AVG(pick_time),2) AS avg_pick_time,
           ROUND(MAX(pick_time),2) AS max_pick_time
    FROM warehouse_picks
    GROUP BY location_id
    ORDER BY avg_pick_time DESC
    LIMIT 10
\"\"\", conn)
print("Top 10 Slowest Locations:")
print(result2)"""),
    code("""# Most-picked products (hot SKUs for re-slotting)
result3 = pd.read_sql_query(\"\"\"
    SELECT product_id, category, COUNT(*) AS total_picks,
           ROUND(AVG(pick_time),2) AS avg_pick_time,
           ROUND(AVG(distance),2) AS avg_distance
    FROM warehouse_picks
    GROUP BY product_id, category
    ORDER BY total_picks DESC
    LIMIT 10
\"\"\", conn)
print("Top 10 Most-Picked Products (Hot SKUs):")
print(result3)"""),

    md("## 6 · Optimisation Simulations"),
    code("""from src.optimization import (
    simulate_reslotting, simulate_batch_picking,
    simulate_route_optimisation,
    plot_before_after_summary, plot_route_comparison
)

df_reslot, reslot_saving = simulate_reslotting(df)
batch_result = simulate_batch_picking(df)
route_result = simulate_route_optimisation(df)"""),
    code("""summary = {
    "Re-Slotting": {
        "before": df["pick_time"].mean(),
        "after":  df_reslot["pick_time"].mean(),
        "saving_pct": reslot_saving,
    },
    "Batch\\nPicking": batch_result,
}
plot_before_after_summary(summary)
plt.show()"""),
    code("""plot_route_comparison(route_result)
plt.show()"""),
    code("""combined = 1 - (1 - reslot_saving/100) * (1 - batch_result['saving_pct']/100)
print(f"🚀 Combined optimisation potential: {combined*100:.1f}% reduction in avg pick time")
print(f"   Current avg pick time:    {df['pick_time'].mean():.2f}s")
print(f"   Projected avg pick time:  {df['pick_time'].mean() * (1-combined):.2f}s")
daily_picks = 5000  # typical fulfilment centre volume
time_saved_per_day = df['pick_time'].mean() * combined * daily_picks
print(f"   Estimated time saved/day: {time_saved_per_day/3600:.1f} labour-hours (at {daily_picks:,} picks/day)")"""),

    md("""## 7 · Recommendations Summary

| Priority | Strategy | Effort | Expected Impact |
|----------|----------|--------|-----------------|
| 🔴 High | Batch picking (3 orders/walk) | Low | ~32% pick time reduction |
| 🟠 Medium | Re-slot top-20% hot products | Medium | ~10% pick time reduction |  
| 🟡 Medium | Zone D product rebalancing | Medium | ~5–8% distance reduction |
| 🟢 Long-term | Route optimisation algorithm | High | 5–15% for multi-item orders |
| 🟢 Long-term | Pick-to-light system in Zone D | High | Reduces search time |

**Bottom line:** Implementing batch picking alone could save ~32% of total pick time,
translating to significant labour cost savings at scale.
"""),
]

nb["cells"] = cells

out = pathlib.Path("notebooks/analysis.ipynb")
out.parent.mkdir(exist_ok=True)
out.write_text(json.dumps(nb, indent=2))
print(f"✅ Notebook created: {out}")
