# 🏭 Warehouse Optimization — Amazon Case Study

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Pandas-2.0+-purple?logo=pandas&logoColor=white" />
  <img src="https://img.shields.io/badge/SQL-Analysis-orange?logo=sqlite&logoColor=white" />
  <img src="https://img.shields.io/badge/Status-Production Ready-brightgreen" />
</p>

> **A complete end-to-end Operations & Supply Chain Analytics project** simulating
> how Amazon could reduce warehouse picking time, eliminate bottlenecks, and
> boost worker productivity through data-driven decisions.

---

## 📌 Problem Statement

In a large-scale fulfilment warehouse, picking (physically retrieving an item
from its storage location) is the most labour-intensive step in order
fulfilment — accounting for **55–65% of total warehouse operating costs**
(industry benchmark).

**Key pain points:**
- Inefficient walking routes waste time on every single order
- High-demand products stored far from dispatch doors increase distance per pick
- Single-item picking ignores consolidation opportunities
- No visibility into which zones or locations are actual bottlenecks

This project analyses a real simulated dataset of 1,243 warehouse picks across
500 orders to **identify inefficiencies and quantify the impact of targeted
optimisation strategies**.

---

## 🏢 Business Context

| Attribute         | Detail                                      |
|-------------------|---------------------------------------------|
| Company           | Amazon (simulated case study)               |
| Warehouse type    | Multi-zone fulfilment centre (20×20 m grid) |
| Product categories| Electronics, Clothing, Grocery              |
| Dataset size      | 1,243 picks · 500 unique orders             |
| Analysis period   | Full operational snapshot                   |

---

## 📂 Project Structure

```
warehouse-optimization-amazon/
│
├── data/
│   └── merged_dataset.csv          ← Raw dataset
│
├── src/
│   ├── data_cleaning.py            ← Load, inspect, and clean data
│   ├── eda.py                      ← 8 professional visualisations
│   └── optimization.py             ← 3 simulation strategies + before/after charts
│
├── sql/
│   └── queries.sql                 ← 12 analytical SQL queries
│
├── visuals/                        ← All saved charts (auto-generated)
│   ├── 01_pick_time_distribution.png
│   ├── 02_zone_efficiency.png
│   ├── 03_location_performance.png
│   ├── 04_zone_category_heatmap.png
│   ├── 05_distance_vs_picktime.png
│   ├── 06_weight_impact.png
│   ├── 07_warehouse_heatmap.png
│   ├── 08_order_size_analysis.png
│   ├── 09_optimisation_simulation.png
│   └── 10_route_optimisation.png
│
├── notebooks/
│   └── analysis.ipynb              ← Full Jupyter walkthrough
│
├── README.md
└── requirements.txt
```

---

## 📊 Dataset Description

| Column        | Type    | Description                                        |
|---------------|---------|----------------------------------------------------|
| `order_id`    | int     | Unique order identifier (1–500)                    |
| `product_id`  | int     | Unique product identifier (1–100)                  |
| `category`    | str     | Product category: Electronics, Clothing, Grocery   |
| `weight`      | float   | Product weight in kg                               |
| `location_id` | int     | Storage location ID in the warehouse               |
| `pick_time`   | float   | Time (seconds) to pick this item                   |
| `x_coord`     | int     | X position of storage location (0–19)              |
| `y_coord`     | int     | Y position of storage location (0–19)              |
| `distance`    | float   | Euclidean distance from dispatch door (metres)     |

**Derived during cleaning:**

| Column        | Description                                              |
|---------------|----------------------------------------------------------|
| `zone`        | Warehouse zone (A–D) derived from x_coord               |
| `pick_speed`  | Picking efficiency = distance ÷ pick_time               |
| `order_size`  | Binned order size (Single / Small / Medium / Large)     |

---

## 🛠 Tools & Technologies

| Tool         | Purpose                                         |
|--------------|-------------------------------------------------|
| Python 3.10+ | Core analysis language                          |
| Pandas       | Data loading, cleaning, transformation          |
| NumPy        | Numerical computations, route heuristics        |
| Matplotlib   | Professional charting                           |
| Seaborn      | Statistical heatmaps                            |
| SQL (SQLite) | Analytical queries, bottleneck detection        |
| Jupyter      | Interactive walkthrough notebook                |

---

## 🔍 Key Insights

### 1 · Zone Efficiency
- **Zone D** has the highest pick volume (524 picks) but also the **longest
  average distance**, making it the primary bottleneck.
- **Zone C** processes the fewest picks — potentially under-utilised.

### 2 · Distance is the #1 Driver of Pick Time
- A linear regression on distance vs pick_time confirms a strong positive
  relationship. Reducing walking distance is the highest-ROI intervention.

### 3 · Product Weight Has Moderate Impact
- Heavier items (>5 kg) show notably longer pick times, likely due to
  slower handling, suggesting heavy items should be placed near mechanical aids.

### 4 · Location-Level Bottlenecks
- The top-15 slowest locations contribute disproportionately to overall
  throughput loss — a classic 80/20 pattern.

### 5 · Order Size vs Pick Time
- Single-item orders have lower per-item pick times, but multi-item orders
  (3+ items) exhibit significantly higher cumulative walk times — ideal
  candidates for batch picking.

---

## ⚙️ Optimisation Recommendations

| Strategy              | Expected Pick Time Reduction | Difficulty |
|-----------------------|------------------------------|------------|
| **Re-Slotting**       | ~10%                         | Medium     |
| **Batch Picking**     | ~32%                         | Low        |
| **Route Optimisation**| Varies by order size         | High       |
| **Combined**          | **~39%**                     | Medium     |

### 1 · Re-Slotting (Product Repositioning)
Move the top-20% most-picked products to storage locations closest to the
dispatch door. Simulation shows a **9.7% reduction** in average pick time
for those SKUs.

### 2 · Batch Picking
Instead of one worker per order, group 3 orders spatially and pick them in
a single walk. Simulation shows a **32% reduction** in per-item pick time.
This is the single highest-ROI intervention.

### 3 · Zone Redesign
Redistribute Grocery items (lowest weight, high velocity) from Zone D to
Zone A/B to reduce average travel distance for the highest-frequency category.

### 4 · Route Optimisation
Implement a nearest-neighbour pick sequence for multi-item orders to minimise
backtracking. Estimated **5–15% distance savings** for orders with 4+ items.

### 5 · Technology Suggestions
- **Pick-to-light** systems in high-density zones to reduce search time
- **Wearable scanners** to eliminate the need to return to a terminal
- **Dynamic slot allocation** — update product positions weekly based on
  recent velocity data

---

## 📈 Visualisations

| # | Chart                            | Key Question Answered                            |
|---|----------------------------------|--------------------------------------------------|
| 1 | Pick Time Distribution           | What does the pick time spread look like?        |
| 2 | Zone Efficiency                  | Which zones are slow?                            |
| 3 | Slowest vs Fastest Locations     | Where are the bottlenecks?                       |
| 4 | Zone × Category Heatmap          | Which category/zone combo is worst?              |
| 5 | Distance vs Pick Time            | Does distance drive pick time?                   |
| 6 | Weight Impact on Pick Time       | Do heavier items take longer?                    |
| 7 | Warehouse Floor Heatmap          | Which physical grid cells are slow?              |
| 8 | Order Size Analysis              | How does order size affect total pick time?      |
| 9 | Optimisation Before vs After     | What are the expected efficiency gains?          |
|10 | Route Comparison                 | How much shorter is the optimised route?         |

---

## 🚀 How to Run the Project

### Prerequisites
```bash
git clone https://github.com/your-username/warehouse-optimization-amazon.git
cd warehouse-optimization-amazon
pip install -r requirements.txt
```

### Run Data Cleaning
```bash
python src/data_cleaning.py
```

### Run EDA (generates all charts)
```bash
python src/eda.py
```

### Run Optimisation Simulations
```bash
python src/optimization.py
```

### Open Jupyter Notebook (full walkthrough)
```bash
jupyter notebook notebooks/analysis.ipynb
```

### Run SQL Queries
Load `data/clean_dataset.csv` into SQLite and run `sql/queries.sql`:
```bash
sqlite3 warehouse.db <<EOF
.mode csv
.import data/merged_dataset.csv warehouse_picks
.read sql/queries.sql
EOF
```

---

## 🔮 Future Improvements

1. **Time-series data** — add timestamp columns to detect peak hours/shifts
2. **Machine learning** — train a pick time prediction model (XGBoost/RF)
3. **Live dashboard** — build a Streamlit app for real-time KPI monitoring
4. **Multi-warehouse** — extend analysis across multiple fulfilment centres
5. **A/B testing framework** — measure actual improvement after slotting changes

---

## 👤 Author

Built as a portfolio project demonstrating end-to-end supply chain analytics
skills: data engineering, EDA, SQL, business insight generation, and
optimisation simulation.

**Skills demonstrated:** Python · Pandas · SQL · Operations Research ·
Supply Chain Analytics · Data Visualisation · Business Communication

---

*Data is simulated for educational purposes. All business figures and
efficiency estimates are based on industry benchmarks and modelling.*
