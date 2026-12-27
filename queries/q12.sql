WITH night_orders AS (
    SELECT customer_id, count(*) AS night_orders
    FROM cleaned_delivered
    WHERE since_launch = 1 AND is_night = 1
    GROUP BY customer_id
),
assigned AS (
    SELECT a.experiment_group,
           a.customer_id,
           coalesce(n.night_orders, 0) AS night_orders
    FROM experiment_assignment a
    LEFT JOIN night_orders n USING (customer_id)
),
group_stats AS (
    SELECT experiment_group,
           sum(night_orders) AS night_orders,
           count(*) AS assigned_users,
           sum(night_orders) * 1.0 / count(*) AS night_orders_per_assigned_user
    FROM assigned
    GROUP BY experiment_group
)
SELECT *,
       100.0 * (
           (SELECT night_orders_per_assigned_user FROM group_stats WHERE experiment_group = 'free_delivery')
           / (SELECT night_orders_per_assigned_user FROM group_stats WHERE experiment_group = 'control')
           - 1
       ) AS lift_pct
FROM group_stats
ORDER BY experiment_group;
