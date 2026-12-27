DROP VIEW IF EXISTS cleaned_delivered;
DROP VIEW IF EXISTS refund_rows;
DROP VIEW IF EXISTS labels;

CREATE VIEW labels AS
WITH normalized AS (
    SELECT
        o.*,
        o.rowid AS source_rowid,
        CASE
            WHEN lower(trim(o.city)) IN ('bengaluru', 'bangalore', 'blr') THEN 'Bengaluru'
            WHEN lower(trim(o.city)) IN ('mumbai', 'bombay') THEN 'Mumbai'
            WHEN lower(trim(o.city)) IN ('gurugram', 'gurgaon') THEN 'Gurugram'
            WHEN lower(trim(o.city)) IN ('hyderabad', 'hyd') THEN 'Hyderabad'
        END AS city_canonical,
        CASE
            WHEN created_at LIKE '%Z' THEN datetime(created_at, '+330 minutes')
            ELSE datetime(created_at)
        END AS created_at_ist,
        CASE WHEN created_at LIKE '%Z' THEN 1 ELSE 0 END AS stamped_utc,
        COALESCE(cast(is_test AS integer), 0) AS test_flag
    FROM orders o
),
numbered AS (
    SELECT
        normalized.*,
        row_number() OVER (PARTITION BY order_id ORDER BY source_rowid) AS order_occurrence
    FROM normalized
)
SELECT
    numbered.*,
    CASE
        WHEN cast(strftime('%H', created_at_ist) AS integer) IN (0, 1, 2, 3) THEN 1
        ELSE 0
    END AS is_night,
    CASE
        WHEN created_at_ist >= '2026-09-28 00:00:00' THEN 1
        ELSE 0
    END AS since_launch,
    CASE WHEN upper(status) = 'REFUNDED' THEN 1 ELSE 0 END AS is_refund,
    CASE WHEN order_occurrence > 1 THEN 1 ELSE 0 END AS is_duplicate
FROM numbered;

CREATE VIEW cleaned_delivered AS
SELECT *
FROM labels
WHERE test_flag = 0
  AND is_duplicate = 0
  AND upper(status) = 'DELIVERED';

CREATE VIEW refund_rows AS
SELECT *
FROM labels
WHERE test_flag = 0
  AND is_refund = 1;
