-- Q4: Does a longer delivery time lead to worse reviews?
-- Concepts: CASE WHEN (bucketing), CTE, conditional aggregation

WITH delivered AS (
    SELECT
        o.order_id,
        julianday(o.order_delivered_customer_date)
          - julianday(o.order_purchase_timestamp) AS delivery_days,
        r.review_score
    FROM orders AS o
    JOIN reviews AS r ON r.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT
    CASE
        WHEN delivery_days <= 7  THEN '1) 0-7 days'
        WHEN delivery_days <= 14 THEN '2) 8-14 days'
        WHEN delivery_days <= 21 THEN '3) 15-21 days'
        WHEN delivery_days <= 30 THEN '4) 22-30 days'
        ELSE                          '5) 30+ days'
    END                                   AS delivery_bucket,
    COUNT(*)                              AS orders,
    ROUND(AVG(review_score), 2)           AS avg_review_score,
    ROUND(100.0 * SUM(CASE WHEN review_score <= 2 THEN 1 ELSE 0 END) / COUNT(*), 1)
                                          AS low_score_pct
FROM delivered
GROUP BY delivery_bucket
ORDER BY delivery_bucket;
