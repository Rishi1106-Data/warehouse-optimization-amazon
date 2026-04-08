-- =============================================================================
-- Amazon Warehouse Optimization — SQL Analysis Queries
-- =============================================================================
-- Database: warehouse_db   Table: warehouse_picks
-- Schema matches merged_dataset.csv with zone and pick_speed derived columns
-- Run these in SQLite, PostgreSQL, or any ANSI-SQL compatible engine.
-- =============================================================================

-- ── 0. Create table (SQLite / PostgreSQL) ────────────────────────────────────
CREATE TABLE IF NOT EXISTS warehouse_picks (
    order_id     INTEGER,
    product_id   INTEGER,
    category     TEXT,
    weight       REAL,
    location_id  INTEGER,
    pick_time    REAL,
    x_coord      INTEGER,
    y_coord      INTEGER,
    distance     REAL,
    zone         TEXT,          -- 'Zone A' … 'Zone D'  (derived)
    pick_speed   REAL           -- distance / pick_time (derived)
);


-- =============================================================================
-- SECTION 1 — OVERVIEW STATISTICS
-- =============================================================================

-- 1a. Dataset overview
SELECT
    COUNT(*)                          AS total_picks,
    COUNT(DISTINCT order_id)          AS unique_orders,
    COUNT(DISTINCT product_id)        AS unique_products,
    COUNT(DISTINCT category)          AS categories,
    ROUND(AVG(pick_time), 2)          AS avg_pick_time_s,
    ROUND(MIN(pick_time), 2)          AS min_pick_time_s,
    ROUND(MAX(pick_time), 2)          AS max_pick_time_s,
    ROUND(AVG(distance), 2)           AS avg_distance_m
FROM warehouse_picks;


-- 1b. Picks and average pick time by category
SELECT
    category,
    COUNT(*)                          AS total_picks,
    ROUND(AVG(pick_time), 2)          AS avg_pick_time_s,
    ROUND(AVG(distance), 2)           AS avg_distance_m,
    ROUND(AVG(weight), 2)             AS avg_weight_kg
FROM warehouse_picks
GROUP BY category
ORDER BY avg_pick_time_s DESC;


-- =============================================================================
-- SECTION 2 — ZONE ANALYSIS
-- =============================================================================

-- 2a. Slowest zones (ranked by average pick time)
SELECT
    zone,
    COUNT(*)                          AS total_picks,
    ROUND(AVG(pick_time), 2)          AS avg_pick_time_s,
    ROUND(AVG(distance), 2)           AS avg_distance_m,
    ROUND(
        (AVG(pick_time) - MIN(AVG(pick_time)) OVER ())
        / NULLIF(MIN(AVG(pick_time)) OVER (), 0) * 100,
        1
    )                                 AS pct_slower_than_best
FROM warehouse_picks
GROUP BY zone
ORDER BY avg_pick_time_s DESC;


-- 2b. Zone × Category breakdown — identify worst combinations
SELECT
    zone,
    category,
    COUNT(*)                          AS picks,
    ROUND(AVG(pick_time), 2)          AS avg_pick_time_s
FROM warehouse_picks
GROUP BY zone, category
ORDER BY avg_pick_time_s DESC
LIMIT 15;


-- =============================================================================
-- SECTION 3 — LOCATION BOTTLENECK DETECTION
-- =============================================================================

-- 3a. Top-15 slowest locations
SELECT
    location_id,
    COUNT(*)                          AS picks,
    ROUND(AVG(pick_time), 2)          AS avg_pick_time_s,
    ROUND(MAX(pick_time), 2)          AS max_pick_time_s,
    ROUND(AVG(distance), 2)           AS avg_distance_m
FROM warehouse_picks
GROUP BY location_id
ORDER BY avg_pick_time_s DESC
LIMIT 15;


-- 3b. Locations where pick_time is 2 standard deviations above the mean (outliers)
WITH stats AS (
    SELECT
        AVG(pick_time)                AS mu,
        -- SQLite lacks STDDEV; using manual variance
        SQRT(AVG(pick_time * pick_time) - AVG(pick_time) * AVG(pick_time)) AS sigma
    FROM warehouse_picks
)
SELECT
    wp.location_id,
    COUNT(*)                          AS slow_picks,
    ROUND(AVG(wp.pick_time), 2)       AS avg_pick_time_s,
    ROUND(s.mu, 2)                    AS global_mean,
    ROUND(s.sigma, 2)                 AS global_std
FROM warehouse_picks wp
CROSS JOIN stats s
WHERE wp.pick_time > s.mu + 2 * s.sigma
GROUP BY wp.location_id, s.mu, s.sigma
ORDER BY slow_picks DESC;


-- =============================================================================
-- SECTION 4 — PRODUCT & ORDER ANALYSIS
-- =============================================================================

-- 4a. Most-picked products (candidates for premium slotting)
SELECT
    product_id,
    category,
    COUNT(*)                          AS total_picks,
    ROUND(AVG(pick_time), 2)          AS avg_pick_time_s,
    ROUND(AVG(distance), 2)           AS avg_distance_m,
    ROUND(AVG(weight), 2)             AS avg_weight_kg
FROM warehouse_picks
GROUP BY product_id, category
ORDER BY total_picks DESC
LIMIT 20;


-- 4b. Average items per order (order size distribution)
SELECT
    items_per_order,
    COUNT(*)                          AS order_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_orders
FROM (
    SELECT order_id, COUNT(*) AS items_per_order
    FROM warehouse_picks
    GROUP BY order_id
) sub
GROUP BY items_per_order
ORDER BY items_per_order;


-- 4c. Orders with the highest total pick time (priority for route optimisation)
SELECT
    order_id,
    COUNT(*)                          AS items,
    ROUND(SUM(pick_time), 2)          AS total_pick_time_s,
    ROUND(SUM(distance), 2)           AS total_distance_m,
    GROUP_CONCAT(DISTINCT zone)       AS zones_visited
FROM warehouse_picks
GROUP BY order_id
ORDER BY total_pick_time_s DESC
LIMIT 20;


-- =============================================================================
-- SECTION 5 — WORKER / SHIFT EFFICIENCY PROXY
-- =============================================================================

-- 5a. Average picking speed by location (distance/time — higher = more efficient)
SELECT
    location_id,
    COUNT(*)                          AS picks,
    ROUND(AVG(pick_speed), 3)         AS avg_pick_speed,
    ROUND(AVG(pick_time), 2)          AS avg_pick_time_s
FROM warehouse_picks
GROUP BY location_id
ORDER BY avg_pick_speed DESC
LIMIT 20;


-- 5b. Efficiency quartiles across all locations
WITH loc_stats AS (
    SELECT
        location_id,
        AVG(pick_time)  AS avg_pt
    FROM warehouse_picks
    GROUP BY location_id
),
quartiles AS (
    SELECT
        location_id,
        avg_pt,
        NTILE(4) OVER (ORDER BY avg_pt) AS efficiency_quartile
    FROM loc_stats
)
SELECT
    efficiency_quartile,
    COUNT(*)                           AS location_count,
    ROUND(MIN(avg_pt), 2)              AS min_avg_pick_time,
    ROUND(MAX(avg_pt), 2)              AS max_avg_pick_time,
    ROUND(AVG(avg_pt), 2)              AS mean_avg_pick_time
FROM quartiles
GROUP BY efficiency_quartile
ORDER BY efficiency_quartile;


-- =============================================================================
-- SECTION 6 — OPTIMISATION IMPACT (SIMULATED)
-- =============================================================================

-- 6a. Potential saving from re-slotting hot products (top-20% frequency)
WITH product_freq AS (
    SELECT product_id, COUNT(*) AS freq
    FROM warehouse_picks
    GROUP BY product_id
),
threshold AS (
    SELECT PERCENTILE_CONT(0.80) WITHIN GROUP (ORDER BY freq) AS p80
    FROM product_freq                  -- use for PostgreSQL; omit for SQLite
),
hot AS (
    SELECT pf.product_id
    FROM product_freq pf
    CROSS JOIN threshold t
    WHERE pf.freq >= t.p80
)
SELECT
    'Hot products (top 20%)'          AS segment,
    COUNT(*)                          AS picks,
    ROUND(AVG(pick_time), 2)          AS current_avg_pick_time_s,
    ROUND(AVG(pick_time) * 0.72, 2)   AS simulated_pick_time_s,
    ROUND(AVG(pick_time) * 0.28, 2)   AS saving_per_pick_s
FROM warehouse_picks
WHERE product_id IN (SELECT product_id FROM hot)
UNION ALL
SELECT
    'Other products',
    COUNT(*),
    ROUND(AVG(pick_time), 2),
    ROUND(AVG(pick_time), 2),
    0.0
FROM warehouse_picks
WHERE product_id NOT IN (SELECT product_id FROM hot);


-- 6b. Batch-picking benefit estimation
-- Compare single-order walks vs batched walks (3 orders per walk)
SELECT
    'Current (single picks)'          AS mode,
    COUNT(DISTINCT order_id)          AS total_walks,
    ROUND(AVG(pick_time), 2)          AS avg_pick_time_s,
    ROUND(SUM(distance), 2)           AS total_distance_m
FROM warehouse_picks
UNION ALL
SELECT
    'Batch picking (3x)'              AS mode,
    CEIL(COUNT(DISTINCT order_id) / 3.0) AS total_walks,
    ROUND(AVG(pick_time) * 0.68, 2)   AS avg_pick_time_s,
    ROUND(SUM(distance) * 0.65, 2)    AS total_distance_m
FROM warehouse_picks;
