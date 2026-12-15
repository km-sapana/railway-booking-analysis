-- Revenue per travel month, and the change from the month before.
WITH monthly AS (
    SELECT strftime('%Y-%m', travel_date) AS month,
           COUNT(*)                       AS bookings,
           SUM(amount)                    AS revenue
    FROM bookings
    WHERE status = 'Confirmed'
    GROUP BY month
)
SELECT month,
       bookings,
       revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 1) AS change_pct
FROM monthly
ORDER BY month;
