# Pages du rapport

Le rapport a 3 pages. Toutes utilisent les mesures du modèle (voir `05_modele_powerbi.md`).
Les segments **Année**, **Pays** et **Type de magasin** sont en haut de chaque page.

## 1. Executive Overview

La vue d'ensemble pour la direction.

- **Cartes KPI** : CA, Marge, Taux de marge, Quantités vendues, Taux de retour, Évolution CA %
- **Courbe** : CA par `year_month` (on voit le pic de novembre-décembre)
- **Histogramme groupé** : CA par trimestre, 1997 contre 1998
- **Carte KPI à part** : Évolution CA comparable %, pour montrer que la vraie croissance est de +8,4 %

## 2. Product Performance

Ce qui se vend, et ce qui revient.

- **Barres** : top 10 marques par CA (`product_brand`)
- **Tableau** : marque, CA, Marge, Taux de marge, Taux de retour (avec mise en forme conditionnelle sur le taux de retour)
- **Nuage de points** : CA (x) et Taux de marge (y) par marque
- **Barres** : top 10 et bottom 10 produits par CA (`product_name`, filtre Top N)

## 3. Regional Performance

Où se fait le chiffre.

- **Barres** : CA par ville (`store_city`)
- **Anneau** : CA par `store_country`
- **Barres** : CA par `sales_region`
- **Barres** : CA par `store_type`
- **Tableau** : classement des magasins (`store_name`, CA, Évolution CA %, Taux de retour)
