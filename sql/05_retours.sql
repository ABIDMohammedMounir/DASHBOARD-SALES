SET search_path TO maven_market;

WITH ventes AS (
    SELECT st.store_country, SUM(s.quantity) AS qte_vendue
    FROM fact_sales s JOIN dim_store st ON st.store_id = s.store_id
    GROUP BY st.store_country
), retours AS (
    SELECT st.store_country, SUM(r.quantity) AS qte_retournee
    FROM fact_returns r JOIN dim_store st ON st.store_id = r.store_id
    GROUP BY st.store_country
)
SELECT v.store_country, v.qte_vendue, r.qte_retournee,
       ROUND(r.qte_retournee * 100.0 / v.qte_vendue, 2) AS taux_retour
FROM ventes v JOIN retours r USING (store_country)
ORDER BY taux_retour DESC;

WITH ventes AS (
    SELECT p.product_brand, SUM(s.quantity) AS qte_vendue
    FROM fact_sales s JOIN dim_product p ON p.product_id = s.product_id
    GROUP BY p.product_brand
), retours AS (
    SELECT p.product_brand, SUM(r.quantity) AS qte_retournee
    FROM fact_returns r JOIN dim_product p ON p.product_id = r.product_id
    GROUP BY p.product_brand
)
SELECT v.product_brand, v.qte_vendue, COALESCE(r.qte_retournee, 0) AS qte_retournee,
       ROUND(COALESCE(r.qte_retournee, 0) * 100.0 / v.qte_vendue, 2) AS taux_retour
FROM ventes v LEFT JOIN retours r USING (product_brand)
ORDER BY taux_retour DESC
LIMIT 10;

WITH ventes AS (
    SELECT store_id, SUM(quantity) AS qte_vendue FROM fact_sales GROUP BY store_id
), retours AS (
    SELECT store_id, SUM(quantity) AS qte_retournee FROM fact_returns GROUP BY store_id
)
SELECT st.store_name, st.store_country, v.qte_vendue, r.qte_retournee,
       ROUND(r.qte_retournee * 100.0 / v.qte_vendue, 2) AS taux_retour
FROM ventes v
JOIN retours r   USING (store_id)
JOIN dim_store st USING (store_id)
ORDER BY taux_retour DESC
LIMIT 5;
