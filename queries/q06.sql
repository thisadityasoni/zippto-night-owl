WITH night_dates AS (
    SELECT distinct date(created_at_ist) AS night_date
    FROM cleaned_delivered
    WHERE since_launch = 1 AND is_night = 1
),
costed AS (
    SELECT d.*,
           0.22 * (coalesce(d.gmv, 0) - coalesce(d.discount, 0))
           + coalesce(d.delivery_fee, 0)
           - coalesce(r.rider_cost_per_order, 0)
           - 7.0 AS contribution_before_store
    FROM cleaned_delivered d
    LEFT JOIN rider_cost r
      ON r.hour = cast(strftime('%H', d.created_at_ist) AS integer)
    WHERE d.since_launch = 1
),
night_store_nights AS (
    SELECT
        (julianday((SELECT max(date(created_at_ist)) FROM cleaned_delivered WHERE since_launch = 1))
         - julianday('2026-09-28') + 1)
        * (SELECT count(*) FROM stores WHERE lower(night_enabled) IN ('1', 'true'))
        * 2300.0 AS total_store_cost
),
night_count AS (
    SELECT count(*) AS n FROM costed WHERE is_night = 1
)
SELECT c.is_night,
       avg(c.contribution_before_store)
       - CASE WHEN c.is_night = 1 THEN n.store_cost ELSE 0 END AS contribution_per_order
FROM costed c
CROSS JOIN (SELECT total_store_cost/n.n AS store_cost
            FROM night_store_nights, night_count n) n
GROUP BY c.is_night
ORDER BY c.is_night DESC;
