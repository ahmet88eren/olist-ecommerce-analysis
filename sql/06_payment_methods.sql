-- Q6: How do customers pay?
-- Concepts: GROUP BY, window function for percentage of total

SELECT
    payment_type,
    COUNT(*)                                            AS payments,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)  AS share_pct,
    ROUND(AVG(payment_value), 2)                        AS avg_payment_value,
    ROUND(AVG(payment_installments), 1)                 AS avg_installments
FROM payments
WHERE payment_type <> 'not_defined'
GROUP BY payment_type
ORDER BY payments DESC;
