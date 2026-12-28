-- A3: Overall, By-City, and By-Week SLA Compliance on delivered orders

-- 1. Overall SLA Compliance
SELECT
    'Overall' AS segment,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered';

-- 2. SLA Compliance by City
SELECT
    city,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY city
ORDER BY compliance_pct DESC;

-- 3. SLA Compliance by Week (STRFTIME '%W' weeks 44-47 mapped to Weeks 1-4)
SELECT
    'Week ' || (CAST(STRFTIME('%W', order_ts) AS INTEGER) - 43) AS week_label,
    STRFTIME('%W', order_ts) AS raw_week_num,
    COUNT(*) AS delivered_orders,
    SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) AS on_time_orders,
    ROUND(100.0 * SUM(CASE WHEN delivery_minutes <= 10.0 THEN 1 ELSE 0 END) / COUNT(*), 2) AS compliance_pct
FROM orders_clean
WHERE status = 'delivered'
GROUP BY week_label, raw_week_num
ORDER BY raw_week_num;
