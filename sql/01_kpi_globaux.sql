SET search_path TO maven_market;

SELECT
    SUM(revenue)                                AS ca,
    SUM(cost)                                   AS cout,
    SUM(profit)                                 AS marge,
    ROUND(SUM(profit) / SUM(revenue) * 100, 1)  AS taux_marge,
    SUM(quantity)                               AS quantites,
    COUNT(DISTINCT customer_id)                 AS clients
FROM fact_sales;

SELECT
    (SELECT SUM(quantity) FROM fact_returns) AS qte_retournee,
    (SELECT SUM(quantity) FROM fact_sales)   AS qte_vendue,
    ROUND((SELECT SUM(quantity) FROM fact_returns) * 100.0
        / (SELECT SUM(quantity) FROM fact_sales), 2) AS taux_retour;

SELECT
    d.year,
    SUM(s.revenue)                                  AS ca,
    SUM(s.profit)                                   AS marge,
    SUM(s.quantity)                                 AS quantites,
    COUNT(DISTINCT s.customer_id)                   AS clients,
    COUNT(DISTINCT s.store_id)                      AS magasins
FROM fact_sales s
JOIN dim_date d ON d.date_key = s.transaction_date
GROUP BY d.year
ORDER BY d.year;
