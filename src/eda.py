"""
eda.py
======
Amazon Warehouse Optimization — Exploratory Data Analysis Module

Generates all professional visualizations and prints key insights.
All figures are saved to the /visuals folder.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
from pathlib import Path

# ── style ─────────────────────────────────────────────────────────────────────
PALETTE   = ["#FF9900", "#232F3E", "#146EB4", "#E47911", "#FEBD69"]  # Amazon palette
ACCENT    = "#FF9900"
DARK      = "#232F3E"
VISUALS   = Path("visuals")
VISUALS.mkdir(exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 150,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "font.family": "DejaVu Sans",
    "axes.titlesize": 14,
    "axes.labelsize": 11,
})


def _save(fig, name: str) -> None:
    path = VISUALS / f"{name}.png"
    fig.savefig(path, bbox_inches="tight", dpi=150)
    plt.close(fig)
    print(f"  📊 Saved: {path}")


# ── 1. Picking Time Distribution ─────────────────────────────────────────────

def plot_pick_time_distribution(df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("Picking Time Distribution", fontsize=16, fontweight="bold", color=DARK)

    # Histogram
    ax = axes[0]
    ax.hist(df["pick_time"], bins=30, color=ACCENT, edgecolor="white", linewidth=0.6)
    ax.axvline(df["pick_time"].mean(), color=DARK, linestyle="--", linewidth=1.5,
               label=f"Mean: {df['pick_time'].mean():.1f}")
    ax.axvline(df["pick_time"].median(), color="#146EB4", linestyle=":", linewidth=1.5,
               label=f"Median: {df['pick_time'].median():.1f}")
    ax.set_xlabel("Pick Time (seconds)")
    ax.set_ylabel("Frequency")
    ax.set_title("Overall Distribution")
    ax.legend()

    # By category
    ax = axes[1]
    for i, cat in enumerate(df["category"].cat.categories):
        subset = df[df["category"] == cat]["pick_time"]
        ax.hist(subset, bins=20, alpha=0.6, color=PALETTE[i], edgecolor="white",
                linewidth=0.4, label=cat)
    ax.set_xlabel("Pick Time (seconds)")
    ax.set_ylabel("Frequency")
    ax.set_title("Distribution by Category")
    ax.legend()

    plt.tight_layout()
    _save(fig, "01_pick_time_distribution")


# ── 2. Zone Efficiency ────────────────────────────────────────────────────────

def plot_zone_efficiency(df: pd.DataFrame) -> None:
    zone_stats = df.groupby("zone", observed=True).agg(
        avg_pick_time=("pick_time", "mean"),
        avg_distance=("distance", "mean"),
        order_count=("order_id", "count"),
    ).reset_index()

    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.suptitle("Warehouse Zone Efficiency Analysis", fontsize=16,
                 fontweight="bold", color=DARK)

    metrics = [
        ("avg_pick_time", "Avg Pick Time (s)", "Slower = less efficient"),
        ("avg_distance",  "Avg Distance (m)",  "Longer routes = more walking"),
        ("order_count",   "Total Orders",       "Volume per zone"),
    ]

    for ax, (col, ylabel, subtitle) in zip(axes, metrics):
        bars = ax.bar(zone_stats["zone"], zone_stats[col],
                      color=PALETTE[:len(zone_stats)], edgecolor="white", linewidth=0.6)
        ax.set_ylabel(ylabel)
        ax.set_title(f"{ylabel}\n({subtitle})")
        # Annotate bars
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 0.3,
                    f"{bar.get_height():.1f}",
                    ha="center", va="bottom", fontsize=9, color=DARK)

    plt.tight_layout()
    _save(fig, "02_zone_efficiency")


# ── 3. Worker / Location Performance ─────────────────────────────────────────

def plot_location_performance(df: pd.DataFrame) -> None:
    loc_stats = (
        df.groupby("location_id")["pick_time"]
        .agg(["mean", "std", "count"])
        .reset_index()
        .rename(columns={"mean": "avg_pick_time", "std": "std_pick_time",
                         "count": "picks"})
        .sort_values("avg_pick_time", ascending=False)
    )

    # Top-10 slowest vs top-10 fastest
    slowest = loc_stats.head(10)
    fastest = loc_stats.tail(10)

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    fig.suptitle("Location Performance — Top 10 Slowest vs Fastest",
                 fontsize=16, fontweight="bold", color=DARK)

    for ax, data, color, label in [
        (axes[0], slowest, "#E05C5C", "Slowest (bottlenecks)"),
        (axes[1], fastest.sort_values("avg_pick_time"), "#5CB85C", "Fastest (benchmarks)"),
    ]:
        ax.barh(data["location_id"].astype(str), data["avg_pick_time"],
                color=color, edgecolor="white", linewidth=0.4)
        ax.set_xlabel("Avg Pick Time (s)")
        ax.set_ylabel("Location ID")
        ax.set_title(label)
        ax.invert_yaxis()

    plt.tight_layout()
    _save(fig, "03_location_performance")


# ── 4. Category Heatmap ───────────────────────────────────────────────────────

def plot_category_zone_heatmap(df: pd.DataFrame) -> None:
    pivot = df.groupby(["zone", "category"], observed=True)["pick_time"].mean().unstack()

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlOrRd",
                linewidths=0.5, ax=ax, cbar_kws={"label": "Avg Pick Time (s)"})
    ax.set_title("Average Picking Time by Zone & Category",
                 fontsize=15, fontweight="bold", color=DARK, pad=12)
    ax.set_xlabel("Product Category")
    ax.set_ylabel("Warehouse Zone")
    plt.tight_layout()
    _save(fig, "04_zone_category_heatmap")


# ── 5. Distance vs Pick Time ──────────────────────────────────────────────────

def plot_distance_vs_picktime(df: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(10, 6))

    for i, cat in enumerate(df["category"].cat.categories):
        subset = df[df["category"] == cat]
        ax.scatter(subset["distance"], subset["pick_time"],
                   alpha=0.4, s=20, color=PALETTE[i], label=cat)

    # Trend line (overall)
    m, b = np.polyfit(df["distance"], df["pick_time"], 1)
    x_line = np.linspace(df["distance"].min(), df["distance"].max(), 200)
    ax.plot(x_line, m * x_line + b, color=DARK, linewidth=2,
            linestyle="--", label=f"Trend (slope={m:.2f})")

    ax.set_xlabel("Distance to Product (m)")
    ax.set_ylabel("Pick Time (s)")
    ax.set_title("Distance vs. Pick Time\n(Key Driver of Picking Efficiency)",
                 fontsize=14, fontweight="bold", color=DARK)
    ax.legend()
    plt.tight_layout()
    _save(fig, "05_distance_vs_picktime")


# ── 6. Weight vs Pick Time ────────────────────────────────────────────────────

def plot_weight_impact(df: pd.DataFrame) -> None:
    weight_bins = pd.cut(df["weight"], bins=5)
    wt_stats = df.groupby(weight_bins, observed=True)["pick_time"].mean().reset_index()
    wt_stats["weight_label"] = wt_stats["weight"].astype(str)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(range(len(wt_stats)), wt_stats["pick_time"],
           color=ACCENT, edgecolor="white", linewidth=0.6)
    ax.set_xticks(range(len(wt_stats)))
    ax.set_xticklabels(wt_stats["weight_label"], rotation=20, ha="right", fontsize=9)
    ax.set_xlabel("Weight Bin (kg)")
    ax.set_ylabel("Avg Pick Time (s)")
    ax.set_title("Impact of Product Weight on Picking Time",
                 fontsize=14, fontweight="bold", color=DARK)
    plt.tight_layout()
    _save(fig, "06_weight_impact")


# ── 7. Warehouse Grid Heatmap ─────────────────────────────────────────────────

def plot_warehouse_heatmap(df: pd.DataFrame) -> None:
    grid = df.groupby(["y_coord", "x_coord"])["pick_time"].mean().unstack(fill_value=0)

    fig, ax = plt.subplots(figsize=(12, 7))
    sns.heatmap(grid, cmap="RdYlGn_r", ax=ax, linewidths=0.3,
                cbar_kws={"label": "Avg Pick Time (s)"})
    ax.set_title("Warehouse Floor Heatmap — Avg Pick Time by Grid Cell\n"
                 "(Red = slow bottleneck | Green = fast zone)",
                 fontsize=14, fontweight="bold", color=DARK, pad=12)
    ax.set_xlabel("X Coordinate")
    ax.set_ylabel("Y Coordinate")
    plt.tight_layout()
    _save(fig, "07_warehouse_heatmap")


# ── 8. Order Size Distribution ────────────────────────────────────────────────

def plot_order_size(df: pd.DataFrame) -> None:
    order_items = df.groupby("order_id")["product_id"].count().reset_index()
    order_items.columns = ["order_id", "item_count"]

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("Order Size Analysis", fontsize=16, fontweight="bold", color=DARK)

    # Histogram
    axes[0].hist(order_items["item_count"], bins=15, color=ACCENT,
                 edgecolor="white", linewidth=0.6)
    axes[0].set_xlabel("Items per Order")
    axes[0].set_ylabel("Number of Orders")
    axes[0].set_title("Distribution of Order Sizes")

    # Avg pick time by item count
    merged = df.merge(order_items, on="order_id")
    size_pt = merged.groupby("item_count")["pick_time"].mean().reset_index()
    axes[1].plot(size_pt["item_count"], size_pt["pick_time"],
                 color=DARK, linewidth=2, marker="o", markersize=4, markerfacecolor=ACCENT)
    axes[1].set_xlabel("Items per Order")
    axes[1].set_ylabel("Avg Pick Time (s)")
    axes[1].set_title("Avg Pick Time vs Order Size")

    plt.tight_layout()
    _save(fig, "08_order_size_analysis")


# ── run all ───────────────────────────────────────────────────────────────────

def run_full_eda(df: pd.DataFrame) -> None:
    print("\n🔍 Running EDA — generating all visualizations …\n")
    plot_pick_time_distribution(df)
    plot_zone_efficiency(df)
    plot_location_performance(df)
    plot_category_zone_heatmap(df)
    plot_distance_vs_picktime(df)
    plot_weight_impact(df)
    plot_warehouse_heatmap(df)
    plot_order_size(df)
    print("\n✅ All charts saved to /visuals\n")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from src.data_cleaning import load_data, clean_data

    df = clean_data(load_data("data/merged_dataset.csv"))
    run_full_eda(df)
