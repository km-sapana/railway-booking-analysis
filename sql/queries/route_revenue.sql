-- Routes ranked by revenue, with each route's share of the total.
SELECT RANK() OVER (ORDER BY SUM(b.amount) DESC)                    AS position,
       t.origin || ' - ' || t.destination                           AS route,
       COUNT(*)                                                     AS bookings,
       SUM(b.amount)                                                AS revenue,
       ROUND(100.0 * SUM(b.amount) / SUM(SUM(b.amount)) OVER (), 1) AS share_pct
FROM bookings b
JOIN trains t ON t.train_no = b.train_no
WHERE b.status = 'Confirmed'
GROUP BY t.train_no
ORDER BY position;
