# Exploration des données

Avant de construire l'ETL, j'ai regardé les 8 fichiers CSV dans le notebook
`notebooks/01_exploration_profilage.ipynb`. Voici ce que j'en retiens.

## Les fichiers

- **Transactions 1997 et 1998** : ~270 000 lignes de ventes (date, produit, client, magasin, quantité)
- **Returns** : ~7 000 lignes de retours (date, produit, magasin, quantité)
- **Products** : 1 560 produits, avec prix et coût
- **Customers** : ~10 000 clients
- **Stores** : 24 magasins (USA, Mexique, Canada)
- **Regions** : 109 régions
- **Calendar** : tous les jours de 1997 et 1998

Il n'y a pas d'identifiant de transaction : une ligne = un produit acheté par un client, un jour, dans un magasin.
Les retours n'ont pas de client.

## Bonne nouvelle

Les données sont plutôt propres : pas de clés en double, pas de produit, client ou magasin
qui n'existe pas, toutes les dates sont dans le calendrier, et le prix de vente est toujours supérieur au coût.

## Ce qui m'a posé question

- **Pas de catégorie produit**, seulement la marque (111 marques). Je vais donc analyser par marque.
- **11 magasins n'apparaissent qu'en 1998.** Le CA double entre 1997 et 1998, mais c'est surtout
  parce qu'il y a plus de magasins. Il faudra comparer aussi sur les 13 magasins présents les deux années.
- Quelques lignes en double (9 ventes, 5 retours). Comme il n'y a pas d'identifiant, je ne peux pas
  savoir si ce sont des erreurs, donc je les garde.
- `recyclable` et `low_fat` valent 1 ou vide → vide = non.
- Un client sans nom de famille, rien de grave.
- Les dates sont au format américain (M/D/YYYY) et certains codes (SKU, code postal) sont lus comme des nombres.

## Premiers chiffres (à confirmer)

En calculant CA = quantité × prix de vente :

- CA total : environ **1,76 M$** (565 K$ en 1997, 1,2 M$ en 1998)
- Marge : environ **60 %**
- Taux de retour : environ **1 %** des quantités vendues
