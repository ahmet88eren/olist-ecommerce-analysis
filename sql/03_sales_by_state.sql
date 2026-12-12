-- Q3: Where are the customers, and how long does delivery take in each state?
-- Concepts: subqueries, date arithmetic with julianday(), HAVING
-- The share is calculated against ALL delivered orders (scalar subquery),
-- so it stays correct even though HAVING hides the very small states.

SELECT
    c.customer_state                                   AS state,
    COUNT(*)                                           AS orders,
    ROUND(SUM(t.order_revenue), 2)                     AS revenue,
    ROUND(100.0 * COUNT(*) / (
        SELECT COUNT(*)
        FROM orders
        WHERE order_status = 'delivered'
          AND order_delivered_customer_date IS NOT NULL
    ), 1)                                              AS share_of_orders_pct,
    ROUND(AVG(julianday(o.order_delivered_customer_date)
            - julianday(o.order_purchase_timestamp)), 1) AS avg_delivery_days
FROM orders AS o
JOIN customers AS c ON c.customer_id = o.customer_id
JOIN (
    -- revenue per order
    SELECT order_id, SUM(price) AS order_revenue
    FROM order_items
    GROUP BY order_id
) AS t ON t.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY state
HAVING COUNT(*) >= 100
ORDER BY orders DESC;
