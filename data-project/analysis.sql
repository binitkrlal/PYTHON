-- Each row represents a fulfilled order for one item.
CREATE VIEW economics AS
SELECT *, Price*(100-Discount)/100 AS Paid,
       CASE WHEN Returned=1 THEN 0 ELSE Price*(100-Discount)/100 END AS Revenue,
       CASE WHEN Returned=1 THEN -2*Freight
            ELSE Price*(100-Discount)/100-Cost-Freight END AS Contribution
FROM orders;

CREATE VIEW category_summary AS
SELECT Category, COUNT(*) AS Orders, SUM(Returned) AS Returns,
       ROUND(100.0*AVG(Returned),2) AS ReturnPct, SUM(Revenue) AS Revenue,
       SUM(Contribution) AS Contribution,
       ROUND(100.0*SUM(Contribution)/NULLIF(SUM(Revenue),0),2) AS MarginPct
FROM economics GROUP BY Category ORDER BY Contribution DESC;

CREATE VIEW promo_review AS
WITH grouped AS (
 SELECT Category, Discount, COUNT(*) AS Orders, ROUND(AVG(Contribution),2) AS PerOrder,
        SUM(CASE WHEN Contribution<0 THEN 1 ELSE 0 END) AS LossOrders
 FROM economics GROUP BY Category, Discount
)
SELECT *, DENSE_RANK() OVER(PARTITION BY Category ORDER BY PerOrder DESC) AS Position
FROM grouped ORDER BY Category, Position;

CREATE VIEW monthly AS
WITH totals AS (
 SELECT substr(Date,1,7) AS Month, SUM(Contribution) AS Contribution
 FROM economics GROUP BY 1
)
SELECT *, Contribution-LAG(Contribution) OVER(ORDER BY Month) AS ChangeINR
FROM totals ORDER BY Month;
