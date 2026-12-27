SELECT 100.0 * sum(is_night) / count(*) AS night_share_pct
FROM cleaned_delivered
WHERE since_launch = 1;
