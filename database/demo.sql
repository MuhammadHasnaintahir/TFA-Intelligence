-- Standalone Oracle APEX report query with fictional textile inventory
WITH stock (product, qty, threshold, cost) AS (
 SELECT 'Cotton yarn', 42, 60, 3200 FROM dual UNION ALL
 SELECT 'Indigo dye', 18, 30, 2400 FROM dual UNION ALL
 SELECT 'Greige fabric', 260, 150, 850 FROM dual UNION ALL
 SELECT 'Polyester thread', 95, 80, 510 FROM dual UNION ALL
 SELECT 'Packing cartons', 35, 50, 120 FROM dual UNION ALL
 SELECT 'Woven labels', 900, 400, 12 FROM dual
)
SELECT product, qty, threshold, cost, qty * cost AS stock_value,
       CASE WHEN qty < threshold THEN threshold - qty ELSE 0 END AS shortage
FROM stock ORDER BY shortage DESC, product
