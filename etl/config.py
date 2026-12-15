import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.engine import URL

from etl.exceptions import ETLError

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")

RAW_DIR = Path(os.getenv("RAW_DATA_DIR", ROOT_DIR / "data" / "Maven-Market-main"))
PROCESSED_DIR = ROOT_DIR / "data" / "processed"
LOG_DIR = ROOT_DIR / "logs"
SCHEMA_FILE = ROOT_DIR / "database" / "schema.sql"
DB_SCHEMA = "maven_market"

DATE_FORMAT = "%m/%d/%Y"

SOURCES = {
    "calendar": ("MavenMarket_Calendar.csv", ["date"]),
    "customers": (
        "MavenMarket_Customers.csv",
        [
            "customer_id", "customer_acct_num", "first_name", "last_name", "customer_address",
            "customer_city", "customer_state_province", "customer_postal_code", "customer_country",
            "birthdate", "marital_status", "yearly_income", "gender", "total_children",
            "num_children_at_home", "education", "acct_open_date", "member_card", "occupation",
            "homeowner",
        ],
    ),
    "products": (
        "MavenMarket_Products.csv",
        [
            "product_id", "product_brand", "product_name", "product_sku", "product_retail_price",
            "product_cost", "product_weight", "recyclable", "low_fat",
        ],
    ),
    "regions": ("MavenMarket_Regions.csv", ["region_id", "sales_district", "sales_region"]),
    "returns": ("MavenMarket_Returns_1997-1998.csv", ["return_date", "product_id", "store_id", "quantity"]),
    "stores": (
        "MavenMarket_Stores.csv",
        [
            "store_id", "region_id", "store_type", "store_name", "store_street_address", "store_city",
            "store_state", "store_country", "store_phone", "first_opened_date", "last_remodel_date",
            "total_sqft", "grocery_sqft",
        ],
    ),
    "transactions_1997": (
        "MavenMarket_Transactions_1997.csv",
        ["transaction_date", "stock_date", "product_id", "customer_id", "store_id", "quantity"],
    ),
    "transactions_1998": (
        "MavenMarket_Transactions_1998.csv",
        ["transaction_date", "stock_date", "product_id", "customer_id", "store_id", "quantity"],
    ),
}

LOAD_ORDER = ["dim_date", "dim_region", "dim_store", "dim_product", "dim_customer", "fact_sales", "fact_returns"]


def database_url() -> URL:
    required = ["PG_HOST", "PG_PORT", "PG_DATABASE", "PG_USER", "PG_PASSWORD"]
    missing = [name for name in required if not os.getenv(name)]
    if missing:
        raise ETLError(
            f"Variables manquantes dans .env : {', '.join(missing)}. "
            "Copiez .env.example en .env et renseignez-les."
        )
    return URL.create(
        "postgresql+psycopg2",
        username=os.environ["PG_USER"],
        password=os.environ["PG_PASSWORD"],
        host=os.environ["PG_HOST"],
        port=int(os.environ["PG_PORT"]),
        database=os.environ["PG_DATABASE"],
    )
