import logging
from pathlib import Path

import pandas as pd

from etl.config import RAW_DIR, SOURCES
from etl.exceptions import ExtractError

logger = logging.getLogger(__name__)


def read_source(name: str, raw_dir: Path = RAW_DIR) -> pd.DataFrame:
    filename, expected_columns = SOURCES[name]
    path = raw_dir / filename
    if not path.exists():
        raise ExtractError(f"Fichier source introuvable : {path}")

    try:
        df = pd.read_csv(path, dtype=str, encoding="utf-8")
    except Exception as exc:
        raise ExtractError(f"Lecture impossible de {path.name} : {exc}") from exc

    missing = sorted(set(expected_columns) - set(df.columns))
    if missing:
        raise ExtractError(f"{path.name} : colonnes manquantes {missing}")
    if df.empty:
        raise ExtractError(f"{path.name} : fichier vide")

    logger.info("Extract  %-18s %8d lignes  (%s)", name, len(df), path.name)
    return df[expected_columns]


def extract_all(raw_dir: Path = RAW_DIR) -> dict[str, pd.DataFrame]:
    return {name: read_source(name, raw_dir) for name in SOURCES}
