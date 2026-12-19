-- One fictional purchase order per row. Amounts are in whole PKR.
WITH orders (vendor, amount) AS (
 SELECT 'Loom Works', 85000 FROM dual UNION ALL
 SELECT 'Dye House', 62000 FROM dual UNION ALL
 SELECT 'Loom Works', 33000 FROM dual UNION ALL
 SELECT 'Weave Supply', 74000 FROM dual UNION ALL
 SELECT 'Box Studio', 26000 FROM dual
)
SELECT vendor, SUM(amount) AS spend, COUNT(*) AS po_count
FROM orders GROUP BY vendor ORDER BY spend DESC, vendor
