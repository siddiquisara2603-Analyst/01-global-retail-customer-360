-- SQLite views over validated fact table, created by run.py.
DROP VIEW IF EXISTS kpi_summary;
CREATE VIEW kpi_summary AS SELECT COUNT(*) valid_rows, SUM(revenue) revenue, SUM(profit) profit, COUNT(DISTINCT customer_id) customers FROM fact;
DROP VIEW IF EXISTS monthly_kpi;
CREATE VIEW monthly_kpi AS SELECT month, SUM(revenue) revenue, SUM(profit) profit, COUNT(*) orders FROM fact GROUP BY month;
DROP VIEW IF EXISTS rfm_sql;
CREATE VIEW rfm_sql AS SELECT customer_id, CAST(JULIANDAY('2026-01-01')-JULIANDAY(MAX(order_date)) AS INTEGER) AS recency_days, COUNT(DISTINCT order_id) frequency, SUM(revenue) monetary FROM fact GROUP BY customer_id;
DROP VIEW IF EXISTS customer_rank;
CREATE VIEW customer_rank AS SELECT *, DENSE_RANK() OVER (ORDER BY monetary DESC) revenue_rank FROM rfm_sql;
