import argparse
import logging
import sys
import time
from datetime import datetime

from etl.config import LOG_DIR, PROCESSED_DIR
from etl.exceptions import ETLError
from etl.extract import extract_all
from etl.transform import transform_all

logger = logging.getLogger("etl")


def setup_logging() -> None:
    LOG_DIR.mkdir(exist_ok=True)
    log_file = LOG_DIR / f"etl_{datetime.now():%Y%m%d_%H%M%S}.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%H:%M:%S",
        handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(log_file, encoding="utf-8")],
    )
    logger.info("Journal : %s", log_file)


def export_processed(tables) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    for name, df in tables.items():
        df.to_csv(PROCESSED_DIR / f"{name}.csv", index=False, encoding="utf-8")
    logger.info("Export   %d tables écrites dans %s", len(tables), PROCESSED_DIR)


def run(skip_load: bool = False) -> None:
    start = time.perf_counter()
    logger.info("===== EXTRACT =====")
    raw = extract_all()
    logger.info("===== TRANSFORM =====")
    tables = transform_all(raw)
    export_processed(tables)
    if skip_load:
        logger.info("===== LOAD ignoré (--skip-load) =====")
    else:
        logger.info("===== LOAD =====")
        from etl.load import load_all
        load_all(tables)
    logger.info("Pipeline terminé avec succès en %.1f s", time.perf_counter() - start)


def main() -> int:
    parser = argparse.ArgumentParser(description="Pipeline ETL Maven Market")
    parser.add_argument("--skip-load", action="store_true", help="ne pas charger dans PostgreSQL")
    args = parser.parse_args()
    setup_logging()
    try:
        run(skip_load=args.skip_load)
    except ETLError as exc:
        logger.error("ÉCHEC du pipeline : %s", exc)
        return 1
    except Exception:
        logger.exception("ÉCHEC inattendu du pipeline")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
