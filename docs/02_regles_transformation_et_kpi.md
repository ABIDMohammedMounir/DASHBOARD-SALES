# Règles de transformation et KPI

Ce que fait l'étape Transform avant de charger les données dans PostgreSQL.

## Nettoyage

- Les deux fichiers de transactions sont fusionnés en une seule table.
- Les dates sont converties (format M/D/YYYY).
- Les codes (SKU, numéro de compte, code postal, téléphone) restent en texte.
- `recyclable`, `low_fat` et `homeowner` deviennent des booléens.
- Le nom de famille vide est remplacé par une chaîne vide.
- Les lignes en double sont gardées, mais signalées dans les logs.
- Le pipeline s'arrête si une clé est en double, si un produit/client/magasin n'existe pas
  ou si une quantité est ≤ 0.

## Colonnes ajoutées

- **Calendrier** : année, trimestre, mois, semaine, jour, week-end
- **Produits** : marge unitaire (prix − coût)
- **Clients** : nom complet, a des enfants (oui/non), ordre des tranches de revenu
- **Magasins** : date de la première vente, et `is_comparable` (magasin qui a vendu en 1997 et en 1998)
- **Ventes** : prix, coût, CA, coût total et marge de chaque ligne
- **Retours** : montant retourné (au prix de vente)

## KPI retenus

- **CA** = quantité × prix de vente
- **Marge** = CA − coût, et **taux de marge** = marge / CA
- **Quantités vendues** et **quantités retournées**
- **Taux de retour** = quantités retournées / quantités vendues
- **Évolution** d'une période à l'autre, en total et sur les magasins comparables

Attention : le prix est le même pour toute la période (pas d'historique, pas de promo),
donc c'est un CA « au prix catalogue ».
