SET search_path TO maven_market;

SELECT st.store_country, COUNT(DISTINCT st.store_id) AS magasins, SUM(s.revenue) AS ca,
       ROUND(SUM(s.revenue) * 100 / SUM(SUM(s.revenue)) OVER (), 1) AS part_ca
FROM fact_sales s
JOIN dim_store st ON st.store_id = s.store_id
GROUP BY st.store_country
ORDER BY ca DESC;

SELECT r.sales_region, COUNT(DISTINCT st.store_id) AS magasins, SUM(s.revenue) AS ca
FROM fact_sales s
JOIN dim_store st  ON st.store_id = s.store_id
JOIN dim_region r  ON r.region_id = st.region_id
GROUP BY r.sales_region
ORDER BY ca DESC;

SELECT st.store_name, st.store_city, st.store_country, st.store_type,
       SUM(s.revenue) AS ca_1998,
       ROUND(SUM(s.revenue) / st.total_sqft, 2) AS ca_par_sqft
FROM fact_sales s
JOIN dim_store st ON st.store_id = s.store_id
JOIN dim_date d   ON d.date_key = s.transaction_date
WHERE d.year = 1998
GROUP BY st.store_id, st.store_name, st.store_city, st.store_country, st.store_type, st.total_sqft
ORDER BY ca_1998 DESC;

SELECT st.store_type, COUNT(DISTINCT st.store_id) AS magasins,
       ROUND(SUM(s.revenue) / COUNT(DISTINCT st.store_id), 0) AS ca_moyen_magasin
FROM fact_sales s
JOIN dim_store st ON st.store_id = s.store_id
JOIN dim_date d   ON d.date_key = s.transaction_date
WHERE d.year = 1998
GROUP BY st.store_type
ORDER BY ca_moyen_magasin DESC;
