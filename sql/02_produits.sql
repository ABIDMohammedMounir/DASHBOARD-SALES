SET search_path TO maven_market;

SELECT
    p.product_brand,
    SUM(s.revenue)                                         AS ca,
    SUM(s.profit)                                          AS marge,
    ROUND(SUM(s.revenue) * 100 / SUM(SUM(s.revenue)) OVER (), 1) AS part_ca
FROM fact_sales s
JOIN dim_product p ON p.product_id = s.product_id
GROUP BY p.product_brand
ORDER BY ca DESC
LIMIT 10;

SELECT p.product_name, p.product_brand, SUM(s.quantity) AS quantites, SUM(s.revenue) AS ca
FROM fact_sales s
JOIN dim_product p ON p.product_id = s.product_id
GROUP BY p.product_name, p.product_brand
ORDER BY ca DESC
LIMIT 10;

SELECT p.product_name, p.product_brand, SUM(s.quantity) AS quantites, SUM(s.revenue) AS ca
FROM fact_sales s
JOIN dim_product p ON p.product_id = s.product_id
GROUP BY p.product_name, p.product_brand
ORDER BY ca
LIMIT 10;

WITH marques AS (
    SELECT p.product_brand, SUM(s.revenue) AS ca
    FROM fact_sales s
    JOIN dim_product p ON p.product_id = s.product_id
    GROUP BY p.product_brand
)
SELECT ROUND(SUM(ca) FILTER (WHERE rang <= 10) * 100 / SUM(ca), 1) AS part_top10_marques
FROM (SELECT ca, RANK() OVER (ORDER BY ca DESC) AS rang FROM marques) t;
