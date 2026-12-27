WITH costed AS (
    SELECT d.*,
           0.22 * (coalesce(d.gmv, 0) - coalesce(d.discount, 0))
           + coalesce(d.delivery_fee, 0)
           - coalesce(r.rider_cost_per_order, 0)
           - 7.0 AS contribution_before_store
    FROM cleaned_delivered d
    LEFT JOIN rider_cost r
      ON r.hour = cast(strftime('%H', d.created_at_ist) AS integer)
    WHERE d.since_launch = 1 AND d.is_night = 1
),
city_store_nights AS (
    SELECT lower(city) AS city,
           (julianday((SELECT max(date(created_at_ist)) FROM cleaned_delivered WHERE since_launch = 1))
            - julianday('2026-09-28') + 1) * count(*) AS nights
    FROM stores
    WHERE lower(night_enabled) IN ('1', 'true')
    GROUP BY lower(city)
)
SELECT c.city_canonical AS city,
       avg(c.contribution_before_store)
       - coalesce(s.nights, 0) * 2300.0 / count(*) AS contribution_per_night_order
FROM costed c
LEFT JOIN city_store_nights s
  ON s.city = lower(c.city_canonical)
GROUP BY c.city_canonical, s.nights
ORDER BY contribution_per_night_order ASC
LIMIT 1;
