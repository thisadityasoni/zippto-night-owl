SELECT is_night,
       100.0 * sum(CASE WHEN delivered_minutes <= promised_minutes THEN 1 ELSE 0 END)
       / count(*) AS on_time_pct
FROM cleaned_delivered
WHERE since_launch = 1
  AND delivered_minutes IS NOT NULL
GROUP BY is_night
ORDER BY is_night DESC;
