WITH delivered_gmv AS (
    SELECT is_night, sum(gmv) AS gmv
    FROM cleaned_delivered
    WHERE since_launch = 1
    GROUP BY is_night
),
refund_gmv AS (
    SELECT is_night, sum(gmv) AS gmv
    FROM refund_rows
    WHERE since_launch = 1
    GROUP BY is_night
)
SELECT d.is_night,
       100.0 * abs(coalesce(r.gmv, 0)) / d.gmv AS refund_rate_pct
FROM delivered_gmv d
LEFT JOIN refund_gmv r USING (is_night)
ORDER BY d.is_night DESC;
