-- Q5: What happens to customer satisfaction when an order arrives later than promised?
-- Concepts: comparing two columns, CASE WHEN, conditional aggregation

SELECT
    CASE
        -- compare calendar days only (the estimated date has no time of day)
        WHEN date(o.order_delivered_customer_date) > date(o.order_estimated_delivery_date)
        THEN 'Late'
        ELSE 'On time'
    END                                                   AS delivery_status,
    COUNT(*)                                              AS orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)    AS share_pct,
    ROUND(AVG(r.review_score), 2)                         AS avg_review_score,
    ROUND(100.0 * SUM(CASE WHEN r.review_score <= 2 THEN 1 ELSE 0 END) / COUNT(*), 1)
                                                          AS low_score_pct
FROM orders AS o
JOIN reviews AS r ON r.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery_status;
