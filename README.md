<div align="center">

# Sales Performance Dashboard – Maven Market

Des fichiers CSV bruts jusqu'à un dashboard Power BI : analyse des ventes d'une chaîne
de supermarchés au Canada, au Mexique et aux USA (1997-1998).

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat&logo=postgresql&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-336791?style=flat)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=flat&logo=powerbi&logoColor=black)
![pytest](https://img.shields.io/badge/pytest-0A9EDC?style=flat&logo=pytest&logoColor=white)

</div>

---

## Chiffres clés

| CA total | Marge | Croissance 1998 | Croissance à magasins comparables | Taux de retour |
|:---:|:---:|:---:|:---:|:---:|
| **1,76 M$** | **1,05 M$** (59,7 %) | **+112 %** | **+8,4 %** | **0,99 %** |

> Le CA double en 1998, mais surtout parce que 11 magasins n'apparaissent dans les ventes qu'à partir de janvier 1998.
> Sur les 13 magasins présents les deux années (tous aux USA), la vraie croissance est de +8,4 %.

La synthèse complète est dans [insights/synthese.md](insights/synthese.md).

## Le projet en bref

![Pipeline du projet](docs/images/pipeline.svg)

1. **Exploration** des données dans un notebook : profilage, qualité, règles de nettoyage
2. **ETL en Python** : nettoyage avec Pandas, puis chargement dans PostgreSQL
3. **Analyse SQL** : KPI, produits, évolution, magasins, retours
4. **Power BI** : modèle en étoile, 21 mesures DAX, rapport de 3 pages

## Modèle de données

Schéma en étoile : 2 tables de faits (ventes et retours) reliées à 5 dimensions.

![Modèle en étoile](docs/images/modele_etoile.svg)

## Le dashboard

### Executive Overview
KPI, CA par mois, 1997 contre 1998.

![Executive Overview](docs/images/executive_overview.png)

### Product Performance
Marques, produits, marge et retours.

![Product Performance](docs/images/product_performance.png)

### Regional Performance
Pays, régions, villes, types de magasin et classement des magasins.

![Regional Performance](docs/images/regional_performance.png)

Le détail des visuels est dans [docs/06_pages_rapport.md](docs/06_pages_rapport.md).

## Organisation du repo

```
├── notebooks/   exploration et profilage des données
├── etl/         pipeline Extract → Transform → Load
├── database/    schéma PostgreSQL et requêtes de contrôle
├── sql/         requêtes d'analyse
├── powerbi/     projet Power BI (.pbip)
├── docs/        profilage, règles, pipeline, résultats, modèle
├── insights/    ce qu'il faut retenir
└── tests/       tests des transformations
```

## Lancer le projet

```bash
pip install -r requirements.txt
cp .env.example .env      # puis mettre son mot de passe PostgreSQL
python -m etl.pipeline    # charge la base (environ 2 min)
python -m pytest          # lance les tests
```

Ensuite, ouvrir `powerbi/sales_performance.pbip` et cliquer sur **Actualiser**.

## Données

Dataset **Maven Market** (Maven Analytics), dans `data/Maven-Market-main/` :
269 720 ventes et 7 087 retours.
