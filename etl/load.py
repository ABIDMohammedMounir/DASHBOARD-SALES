import logging
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

from etl.config import DB_SCHEMA, LOAD_ORDER, SCHEMA_FILE, database_url
from etl.exceptions import LoadError

logger = logging.getLogger(__name__)

RECONCILIATION_CHECKS = [
    ("fact_sales", "SUM(quantity)", "quantity"),
    ("fact_sales", "SUM(revenue)", "revenue"),
    ("fact_sales", "SUM(profit)", "profit"),
    ("fact_returns", "SUM(quantity)", "quantity"),
    ("fact_returns", "SUM(return_amount)", "return_amount"),
]


def get_engine() -> Engine:
    return create_engine(database_url())


def ensure_database() -> None:
    url = database_url()
    admin = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with admin.connect() as conn:
            exists = conn.execute(text("SELECT 1 FROM pg_database WHERE datname = :db"),
                                  {"db": url.database}).scalar()
            if not exists:
                conn.exec_driver_sql(f'CREATE DATABASE "{url.database}"')
                logger.info("Load     base %s créée", url.database)
    except Exception as exc:
        raise LoadError(f"Connexion PostgreSQL impossible : {exc.__class__.__name__}: {exc}") from exc
    finally:
        admin.dispose()


def create_schema(engine: Engine, schema_file: Path = SCHEMA_FILE) -> None:
    ddl = schema_file.read_text(encoding="utf-8")
    with engine.begin() as conn:
        conn.exec_driver_sql(ddl)
    logger.info("Load     schéma %s recréé à partir de %s", DB_SCHEMA, schema_file.name)


def load_tables(engine: Engine, tables: dict[str, pd.DataFrame]) -> None:
    with engine.begin() as conn:
        for name in LOAD_ORDER:
            df = tables[name]
            df.to_sql(name, conn, schema=DB_SCHEMA, if_exists="append", index=False,
                      method="multi", chunksize=5000)
            logger.info("Load     %-13s %8d lignes", name, len(df))


def verify_load(engine: Engine, tables: dict[str, pd.DataFrame]) -> None:
    errors = []
    with engine.connect() as conn:
        for name in LOAD_ORDER:
            db_count = conn.execute(text(f"SELECT COUNT(*) FROM {DB_SCHEMA}.{name}")).scalar_one()
            if db_count != len(tables[name]):
                errors.append(f"{name} : {db_count} lignes en base pour {len(tables[name])} attendues")

        for name, expression, column in RECONCILIATION_CHECKS:
            db_value = float(conn.execute(text(f"SELECT {expression} FROM {DB_SCHEMA}.{name}")).scalar_one())
            expected = float(tables[name][column].sum())
            if abs(db_value - expected) > 0.01:
                errors.append(f"{name}.{column} : {db_value:,.2f} en base pour {expected:,.2f} attendu")
            else:
                logger.info("Contrôle %-13s %-19s %16s OK", name, expression, f"{db_value:,.2f}")

    if errors:
        raise LoadError("Contrôles après chargement en échec :\n  - " + "\n  - ".join(errors))
    logger.info("Contrôle nombres de lignes des %d tables OK", len(LOAD_ORDER))


def load_all(tables: dict[str, pd.DataFrame]) -> None:
    ensure_database()
    engine = get_engine()
    try:
        create_schema(engine)
        load_tables(engine, tables)
        verify_load(engine, tables)
    finally:
        engine.dispose()
