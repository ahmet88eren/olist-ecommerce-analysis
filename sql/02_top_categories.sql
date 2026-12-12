-- Q2: Which product categories bring the most revenue, and are their customers happy?
-- Concepts: multi-table JOIN, LEFT JOIN, aggregate functions, ORDER BY + LIMIT

SELECT
    p.product_category_name_english       AS category,
    COUNT(DISTINCT o.order_id)            AS orders,
    ROUND(SUM(oi.price), 2)               AS revenue,
    ROUND(AVG(oi.price), 2)               AS avg_item_price,
    ROUND(AVG(r.review_score), 2)         AS avg_review_score
FROM order_items AS oi
JOIN orders   AS o ON o.order_id   = oi.order_id
JOIN products AS p ON p.product_id = oi.product_id
LEFT JOIN reviews AS r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY category
ORDER BY revenue DESC
LIMIT 10;
