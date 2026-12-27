SELECT is_night,
       avg(gmv) AS average_gmv
FROM cleaned_delivered
WHERE since_launch = 1
GROUP BY is_night
ORDER BY is_night DESC;
