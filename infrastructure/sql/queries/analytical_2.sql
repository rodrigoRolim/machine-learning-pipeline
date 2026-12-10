SELECT 
    p.category,
    COUNT(t.transaction_id) AS total_transactions,
    ROUND(SUM(t.amount), 2) AS total_revenue
FROM transactions t
JOIN products p
    ON t.product_id = p.product_id
GROUP BY p.category
ORDER BY total_revenue DESC;