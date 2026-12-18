-- 03_checks.sql
-- Part A: run after loading the CSVs.  Part B: run after 02_enable_ct_cdc.sql.

-- ===== Part A: data checks =====

-- A1. Row counts (expect 500 / 5 / 145 / 8000 / 78)
SELECT 'customers' AS table_name, COUNT(*) AS row_count FROM dbo.customers
UNION ALL SELECT 'restaurants',       COUNT(*) FROM dbo.restaurants
UNION ALL SELECT 'menu_items',        COUNT(*) FROM dbo.menu_items
UNION ALL SELECT 'historical_orders', COUNT(*) FROM dbo.historical_orders
UNION ALL SELECT 'reviews',           COUNT(*) FROM dbo.reviews;

-- A2. Cents survived the load (expect a number well above 0)
SELECT COUNT(*) AS orders_with_cents
FROM dbo.historical_orders
WHERE total_amount <> FLOOR(total_amount);

-- A3. Date range of history (expect about 182 days, 2026-06-18 to 2026-12-16)
SELECT MIN(order_timestamp) AS first_order,
       MAX(order_timestamp) AS last_order,
       COUNT(DISTINCT CAST(order_timestamp AS DATE)) AS order_days
FROM dbo.historical_orders;

-- A4. Items column is valid JSON in every row (expect 0)
SELECT COUNT(*) AS bad_json_rows
FROM dbo.historical_orders
WHERE ISJSON(items) = 0;

-- ===== Part B: Change Tracking and CDC checks =====

-- B1. Database CT on, retention 14 DAYS
SELECT DB_NAME(database_id) AS database_name,
       is_auto_cleanup_on, retention_period, retention_period_units_desc
FROM sys.change_tracking_databases
WHERE database_id = DB_ID();

-- B2. Tables with CT (expect 5 rows)
SELECT SCHEMA_NAME(t.schema_id) + '.' + t.name AS table_name
FROM sys.change_tracking_tables ct
JOIN sys.tables t ON ct.object_id = t.object_id
ORDER BY table_name;

-- B3. Database CDC on (expect 1)
SELECT name, is_cdc_enabled FROM sys.databases WHERE database_id = DB_ID();

-- B4. Tables tracked by CDC (expect is_tracked_by_cdc = 1 for all 5)
SELECT name AS table_name, is_tracked_by_cdc
FROM sys.tables
WHERE schema_id = SCHEMA_ID('dbo')
  AND name IN ('customers','restaurants','menu_items','historical_orders','reviews')
ORDER BY name;
