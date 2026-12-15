# Pipeline ETL

Les données passent par 3 étapes :

1. **Extract** (`etl/extract.py`) : lecture des CSV
2. **Transform** (`etl/transform.py`) : nettoyage et calculs avec Pandas
3. **Load** (`etl/load.py`) : chargement dans PostgreSQL

`etl/pipeline.py` lance tout dans l'ordre. Les transformations sont faites en Python **avant**
le chargement (c'est bien un ETL, pas un ELT).

## Lancer le pipeline

```bash
pip install -r requirements.txt
# copier .env.example en .env et mettre son mot de passe PostgreSQL
python -m etl.pipeline
```

La base `maven_market` est créée si elle n'existe pas. Les tables sont dans le schéma `maven_market`
(pas dans `public`). Chaque lancement recharge tout depuis zéro, et un fichier de log est écrit dans `logs/`.

Pour tester sans base de données : `python -m etl.pipeline --skip-load`
Pour les tests : `python -m pytest`

## Les tables

- `fact_sales` : les ventes (269 720 lignes)
- `fact_returns` : les retours (7 087 lignes)
- `dim_product`, `dim_customer`, `dim_store`, `dim_region`, `dim_date`

Le schéma est dans `database/schema.sql`.

## Vérifications

À la fin du chargement, le pipeline compare la base avec les données Pandas (nombre de lignes,
quantités, CA, marge). Tout correspond. J'ai aussi lancé `database/controls.sql` dans PostgreSQL :
pas d'incohérence.

Le chargement prend un peu plus d'une minute, surtout à cause de la table des ventes.
