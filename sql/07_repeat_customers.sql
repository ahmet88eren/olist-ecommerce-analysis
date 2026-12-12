-- Q7: How many customers come back and buy again?
-- Note: customer_id is created per order; customer_unique_id identifies the real person.
-- Concepts: two-level aggregation with a CTE, CASE WHEN

WITH orders_per_customer AS (
    SELECT
        c.customer_unique_id,
        COUNT(DISTINCT o.order_id) AS order_count
    FROM orders AS o
    JOIN customers AS c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
)
SELECT
    CASE
        WHEN order_count = 1 THEN '1 order'
        WHEN order_count = 2 THEN '2 orders'
        ELSE '3+ orders'
    END                                                 AS customer_group,
    COUNT(*)                                            AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)  AS share_pct
FROM orders_per_customer
GROUP BY customer_group
ORDER BY customer_group;
