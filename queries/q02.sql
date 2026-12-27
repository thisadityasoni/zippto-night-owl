WITH delivered AS (
    SELECT city_canonical AS city, sum(gmv) AS delivered_gmv
    FROM cleaned_delivered
    WHERE since_launch = 1
    GROUP BY city_canonical
),
refunds AS (
    SELECT city_canonical AS city, sum(gmv) AS refund_gmv
    FROM refund_rows
    WHERE since_launch = 1
    GROUP BY city_canonical
),
net AS (
    SELECT d.city,
           d.delivered_gmv,
           coalesce(r.refund_gmv, 0) AS refund_gmv,
           d.delivered_gmv + coalesce(r.refund_gmv, 0) AS net_gmv
    FROM delivered d
    LEFT JOIN refunds r USING (city)
)
SELECT city, delivered_gmv, refund_gmv, net_gmv,
       dense_rank() OVER (ORDER BY net_gmv DESC) AS rank
FROM net
ORDER BY rank;
