-- Q1: How did sales develop month by month?
-- Concepts: CTE (WITH), JOIN, GROUP BY, window function (LAG)
-- Revenue = sum of item prices (shipping excluded), delivered orders only.
-- Period: 2017-01 to 2018-08 (the months with complete data).

WITH monthly AS (
    SELECT
        strftime('%Y-%m', o.order_purchase_timestamp) AS month,
        COUNT(DISTINCT o.order_id)                    AS orders,
        ROUND(SUM(oi.price), 2)                       AS revenue
    FROM orders AS o
    JOIN order_items AS oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_purchase_timestamp >= '2017-01-01'
      AND o.order_purchase_timestamp <  '2018-09-01'
    GROUP BY month
)
SELECT
    month,
    orders,
    revenue,
    ROUND(revenue / orders, 2) AS avg_order_value,
    ROUND(
        100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
              / LAG(revenue) OVER (ORDER BY month),
        1
    ) AS revenue_growth_pct
FROM monthly
ORDER BY month;
