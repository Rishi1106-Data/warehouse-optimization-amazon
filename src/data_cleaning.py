"""
data_cleaning.py
================
Amazon Warehouse Optimization — Data Cleaning Module

Loads the raw merged dataset, performs quality checks,
cleans the data, and returns a ready-to-analyse DataFrame.
"""

import pandas as pd
import numpy as np


# ── helpers ──────────────────────────────────────────────────────────────────

def load_data(filepath: str) -> pd.DataFrame:
    """Load CSV and print a quick summary."""
    df = pd.read_csv(filepath)
    print(f"✅ Loaded dataset: {df.shape[0]:,} rows × {df.shape[1]} columns")
    return df


def inspect_data(df: pd.DataFrame) -> None:
    """Print data types, missing values, and basic statistics."""
    print("\n── Column dtypes ──────────────────────────────")
    print(df.dtypes)

    print("\n── Missing values ─────────────────────────────")
    missing = df.isnull().sum()
    print(missing[missing > 0] if missing.any() else "  No missing values found.")

    print("\n── Descriptive statistics ─────────────────────")
    print(df.describe(include="all").T)

    print("\n── Duplicate rows ─────────────────────────────")
    dups = df.duplicated().sum()
    print(f"  {dups} duplicate row(s) found.")


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Perform all cleaning steps:
    1. Remove duplicates
    2. Handle missing values (none expected, but guard anyway)
    3. Enforce correct dtypes
    4. Remove physically impossible values
    5. Derive helper columns
    """
    original_rows = len(df)

    # ── 1. Remove duplicates ──────────────────────────────────────────────
    df = df.drop_duplicates()
    dropped = original_rows - len(df)
    if dropped:
        print(f"  Removed {dropped} duplicate row(s).")

    # ── 2. Missing values ─────────────────────────────────────────────────
    # pick_time and distance could be missing if sensors failed — drop those
    df = df.dropna(subset=["pick_time", "distance"])

    # weight: impute with category median if missing
    if df["weight"].isnull().any():
        df["weight"] = df.groupby("category")["weight"].transform(
            lambda x: x.fillna(x.median())
        )

    # ── 3. Dtypes ─────────────────────────────────────────────────────────
    df["order_id"]    = df["order_id"].astype(int)
    df["product_id"]  = df["product_id"].astype(int)
    df["location_id"] = df["location_id"].astype(int)
    df["category"]    = df["category"].astype("category")

    # ── 4. Sanity checks ──────────────────────────────────────────────────
    # pick_time must be positive
    df = df[df["pick_time"] > 0]
    # distance must be non-negative
    df = df[df["distance"] >= 0]
    # weight must be positive
    df = df[df["weight"] > 0]
    # coordinates in [0, 19]
    df = df[(df["x_coord"].between(0, 19)) & (df["y_coord"].between(0, 19))]

    # ── 5. Derived columns ────────────────────────────────────────────────
    # Warehouse zone derived from x-coordinate (4 quadrants of a 20×20 grid)
    df["zone"] = pd.cut(
        df["x_coord"],
        bins=[-1, 4, 9, 14, 19],
        labels=["Zone A", "Zone B", "Zone C", "Zone D"],
    )

    # Picking speed: distance per unit time (efficiency proxy)
    df["pick_speed"] = df["distance"] / df["pick_time"]

    # Bins for order size (items per order)
    items_per_order = df.groupby("order_id")["product_id"].transform("count")
    df["order_size"] = pd.cut(
        items_per_order,
        bins=[0, 1, 3, 6, 100],
        labels=["Single", "Small", "Medium", "Large"],
    )

    print(f"\n✅ Clean dataset ready: {len(df):,} rows, {df.shape[1]} columns")
    return df.reset_index(drop=True)


def save_clean_data(df: pd.DataFrame, output_path: str) -> None:
    df.to_csv(output_path, index=False)
    print(f"💾 Saved clean dataset → {output_path}")


# ── entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    RAW  = "data/merged_dataset.csv"
    OUT  = "data/clean_dataset.csv"

    df_raw   = load_data(RAW)
    inspect_data(df_raw)
    df_clean = clean_data(df_raw)
    save_clean_data(df_clean, OUT)
