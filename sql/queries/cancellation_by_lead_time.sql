-- Do people who book early cancel more often?
WITH lead AS (
    SELECT status,
           julianday(travel_date) - julianday(booking_date) AS days_ahead
    FROM bookings
)
SELECT CASE
           WHEN days_ahead <= 7  THEN '0-7 days'
           WHEN days_ahead <= 30 THEN '8-30 days'
           WHEN days_ahead <= 60 THEN '31-60 days'
           ELSE 'Over 60 days'
       END                                                    AS booked_ahead,
       COUNT(*)                                               AS bookings,
       SUM(status = 'Cancelled')                              AS cancelled,
       ROUND(100.0 * SUM(status = 'Cancelled') / COUNT(*), 1) AS cancelled_pct
FROM lead
GROUP BY booked_ahead
ORDER BY MIN(days_ahead);
