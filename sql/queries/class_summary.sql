-- Bookings, revenue and cancellation rate for each travel class.
SELECT travel_class,
       COUNT(*)                                                      AS bookings,
       SUM(CASE WHEN status = 'Confirmed' THEN amount ELSE 0 END)    AS revenue,
       ROUND(100.0 * SUM(status = 'Cancelled') / COUNT(*), 1)        AS cancelled_pct
FROM bookings
GROUP BY travel_class
ORDER BY revenue DESC;
