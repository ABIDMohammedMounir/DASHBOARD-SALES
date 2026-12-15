SET search_path TO maven_market;

SELECT d.year_month, SUM(s.revenue) AS ca, SUM(s.quantity) AS quantites
FROM fact_sales s
JOIN dim_date d ON d.date_key = s.transaction_date
GROUP BY d.year_month
ORDER BY d.year_month;

SELECT
    CASE WHEN st.is_comparable THEN 'magasins comparables' ELSE 'nouveaux magasins' END AS perimetre,
    SUM(s.revenue) FILTER (WHERE d.year = 1997) AS ca_1997,
    SUM(s.revenue) FILTER (WHERE d.year = 1998) AS ca_1998
FROM fact_sales s
JOIN dim_date d   ON d.date_key = s.transaction_date
JOIN dim_store st ON st.store_id = s.store_id
GROUP BY st.is_comparable;

SELECT
    ROUND((SUM(s.revenue) FILTER (WHERE d.year = 1998)
         / SUM(s.revenue) FILTER (WHERE d.year = 1997) - 1) * 100, 1) AS croissance_totale,
    ROUND((SUM(s.revenue) FILTER (WHERE d.year = 1998 AND st.is_comparable)
         / SUM(s.revenue) FILTER (WHERE d.year = 1997 AND st.is_comparable) - 1) * 100, 1) AS croissance_comparable
FROM fact_sales s
JOIN dim_date d   ON d.date_key = s.transaction_date
JOIN dim_store st ON st.store_id = s.store_id;

SELECT d.year, d.quarter, SUM(s.revenue) AS ca
FROM fact_sales s
JOIN dim_date d ON d.date_key = s.transaction_date
GROUP BY d.year, d.quarter
ORDER BY d.year, d.quarter;

SELECT d.day_of_week, d.day_name, ROUND(SUM(s.revenue) / COUNT(DISTINCT d.date_key), 2) AS ca_moyen_jour
FROM fact_sales s
JOIN dim_date d ON d.date_key = s.transaction_date
GROUP BY d.day_of_week, d.day_name
ORDER BY d.day_of_week;
