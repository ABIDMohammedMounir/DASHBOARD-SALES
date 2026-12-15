# Modèle Power BI

Les 7 tables de PostgreSQL sont importées dans Power BI (`powerbi/sales_performance.pbix`).

## Tables et relations

Schéma en étoile classique :

- `fact_sales` → `dim_date` (transaction_date), `dim_product`, `dim_customer`, `dim_store`
- `fact_returns` → `dim_date` (return_date), `dim_product`, `dim_store`
- `dim_store` → `dim_region`

Toutes les relations sont en plusieurs-à-un, filtre dans un seul sens.
`dim_date` est marquée comme table de dates.

## Petits réglages

- Les clés et les colonnes de faits sont masquées : on passe par les mesures.
- `month_name` est triée par `month`, `day_name` par `day_of_week`,
  `yearly_income` par `yearly_income_order`.
- Les colonnes pays / état / ville sont catégorisées pour les cartes.

## Mesures

| Dossier | Mesures |
|---|---|
| Ventes | CA, Coût, Marge, Taux de marge, Quantités vendues, Nb transactions, Panier moyen, Nb clients |
| Évolution | CA N-1, Évolution CA %, Marge N-1, Évolution marge %, CA mois précédent, Évolution CA vs mois précédent %, CA cumul annuel |
| Magasins comparables | CA comparable, CA comparable N-1, Évolution CA comparable % |
| Retours | Quantités retournées, Montant retourné, Taux de retour |

## Contrôle

Les mesures donnent les mêmes chiffres que l'analyse SQL :

| Année | CA | Marge | Taux de retour | Évolution CA | Évolution comparable |
|---|---|---|---|---|---|
| 1997 | 565 K$ | 337 K$ | 0,99 % | | |
| 1998 | 1,2 M$ | 716 K$ | 1,00 % | +112 % | +8,4 % |
