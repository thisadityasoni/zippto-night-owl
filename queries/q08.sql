WITH night_customers AS (
    SELECT customer_id, count(*) AS night_orders
    FROM cleaned_delivered
    WHERE since_launch = 1 AND is_night = 1
    GROUP BY customer_id
)
SELECT 100.0 * sum(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) / count(*) AS repeat_rate_pct
FROM night_customers;
