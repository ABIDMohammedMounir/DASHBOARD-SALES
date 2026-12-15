SET search_path TO maven_market;

SELECT 'dim_date'     AS table_name, COUNT(*) AS lignes,    730 AS attendu FROM dim_date
UNION ALL SELECT 'dim_region',   COUNT(*),    109 FROM dim_region
UNION ALL SELECT 'dim_store',    COUNT(*),     24 FROM dim_store
UNION ALL SELECT 'dim_product',  COUNT(*),   1560 FROM dim_product
UNION ALL SELECT 'dim_customer', COUNT(*),  10281 FROM dim_customer
UNION ALL SELECT 'fact_sales',   COUNT(*), 269720 FROM fact_sales
UNION ALL SELECT 'fact_returns', COUNT(*),   7087 FROM fact_returns;

SELECT
    SUM(quantity)              AS quantites_vendues,
    SUM(revenue)               AS chiffre_affaires,
    SUM(cost)                  AS cout,
    SUM(profit)                AS marge_brute
FROM fact_sales;

SELECT SUM(quantity) AS quantites_retournees,
       SUM(return_amount) AS montant_retourne
FROM fact_returns;

SELECT COUNT(*) AS lignes_incoherentes
FROM fact_sales
WHERE revenue <> ROUND(quantity * unit_price, 2)
   OR cost    <> ROUND(quantity * unit_cost, 2)
   OR profit  <> revenue - cost;

SELECT COUNT(*) AS prix_differents
FROM fact_sales s
JOIN dim_product p USING (product_id)
WHERE s.unit_price <> p.product_retail_price
   OR s.unit_cost  <> p.product_cost;

SELECT MIN(date_key) AS debut, MAX(date_key) AS fin,
       (MAX(date_key) - MIN(date_key) + 1) - COUNT(*) AS jours_manquants
FROM dim_date;

SELECT 'ventes' AS fait, MIN(transaction_date) AS debut, MAX(transaction_date) AS fin FROM fact_sales
UNION ALL
SELECT 'retours', MIN(return_date), MAX(return_date) FROM fact_returns;

SELECT is_comparable, COUNT(*) AS magasins,
       MIN(first_sale_date) AS premiere_vente_min, MAX(first_sale_date) AS premiere_vente_max
FROM dim_store
GROUP BY is_comparable;

SELECT COUNT(*) FILTER (WHERE product_id IS NULL OR customer_id IS NULL OR store_id IS NULL) AS cles_nulles
FROM fact_sales;
