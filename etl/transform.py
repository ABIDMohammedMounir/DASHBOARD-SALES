import logging

import pandas as pd

from etl.config import DATE_FORMAT
from etl.exceptions import DataQualityError

logger = logging.getLogger(__name__)

INCOME_ORDER = {
    "$10K - $30K": 1, "$30K - $50K": 2, "$50K - $70K": 3, "$70K - $90K": 4,
    "$90K - $110K": 5, "$110K - $130K": 6, "$130K - $150K": 7, "$150K +": 8,
}


def to_date(series: pd.Series, column: str, required: bool = True) -> pd.Series:
    converted = pd.to_datetime(series, format=DATE_FORMAT, errors="coerce")
    invalid = converted.isna() & series.notna()
    if invalid.any():
        raise DataQualityError(f"{column} : {invalid.sum()} date(s) invalide(s), ex. {series[invalid].iloc[0]!r}")
    if required and converted.isna().any():
        raise DataQualityError(f"{column} : {converted.isna().sum()} date(s) manquante(s)")
    return converted.dt.date


def to_int(series: pd.Series, column: str) -> pd.Series:
    converted = pd.to_numeric(series, errors="coerce")
    if converted.isna().any():
        raise DataQualityError(f"{column} : {converted.isna().sum()} valeur(s) non numérique(s) ou vide(s)")
    if (converted % 1 != 0).any():
        raise DataQualityError(f"{column} : valeurs décimales inattendues")
    return converted.astype("int64")


def to_decimal(series: pd.Series, column: str) -> pd.Series:
    converted = pd.to_numeric(series, errors="coerce")
    if converted.isna().any():
        raise DataQualityError(f"{column} : {converted.isna().sum()} valeur(s) non numérique(s) ou vide(s)")
    return converted.astype("float64")


def flag_to_bool(series: pd.Series) -> pd.Series:
    unexpected = series.dropna()[~series.dropna().isin(["1", "0"])]
    if not unexpected.empty:
        raise DataQualityError(f"Indicateur : valeurs inattendues {sorted(unexpected.unique())}")
    return series.eq("1")


def yn_to_bool(series: pd.Series, column: str) -> pd.Series:
    unexpected = series.dropna()[~series.dropna().isin(["Y", "N"])]
    if not unexpected.empty:
        raise DataQualityError(f"{column} : valeurs inattendues {sorted(unexpected.unique())}")
    return series.map({"Y": True, "N": False})


def check_unique(df: pd.DataFrame, key: str, table: str) -> None:
    duplicated = df[key].duplicated()
    if duplicated.any():
        raise DataQualityError(f"{table}.{key} : {duplicated.sum()} clé(s) en double")


def check_foreign_key(child: pd.DataFrame, column: str, parent: pd.DataFrame, parent_key: str, label: str) -> None:
    orphans = ~child[column].isin(parent[parent_key])
    if orphans.any():
        sample = child.loc[orphans, column].unique()[:5].tolist()
        raise DataQualityError(f"{label} : {orphans.sum()} ligne(s) orpheline(s), ex. {sample}")


def check_positive(series: pd.Series, column: str) -> None:
    if (series <= 0).any():
        raise DataQualityError(f"{column} : {(series <= 0).sum()} valeur(s) nulle(s) ou négative(s)")


def report_exact_duplicates(df: pd.DataFrame, table: str) -> None:
    count = int(df.duplicated().sum())
    if count:
        logger.warning("%s : %d ligne(s) strictement identique(s) conservée(s) (pas d'identifiant de transaction)",
                       table, count)


def transform_calendar(raw: pd.DataFrame) -> pd.DataFrame:
    dates = pd.to_datetime(to_date(raw["date"], "calendar.date"))
    if dates.duplicated().any():
        raise DataQualityError("calendar.date : dates en double")
    expected = pd.date_range(dates.min(), dates.max(), freq="D")
    if len(expected) != len(dates):
        raise DataQualityError(f"calendar : {len(expected) - len(dates)} jour(s) manquant(s)")

    dates = dates.sort_values().reset_index(drop=True)
    iso = dates.dt.isocalendar()
    return pd.DataFrame({
        "date_key": dates.dt.date,
        "year": dates.dt.year,
        "quarter": dates.dt.quarter,
        "month": dates.dt.month,
        "month_name": dates.dt.strftime("%B"),
        "year_month": dates.dt.strftime("%Y-%m"),
        "week_of_year": iso["week"].astype("int64"),
        "day_of_week": dates.dt.day_of_week + 1,
        "day_name": dates.dt.strftime("%A"),
        "is_weekend": dates.dt.day_of_week >= 5,
    })


def transform_regions(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df["region_id"] = to_int(df["region_id"], "regions.region_id")
    check_unique(df, "region_id", "regions")
    for col in ["sales_district", "sales_region"]:
        df[col] = df[col].str.strip()
    return df


def transform_stores(raw: pd.DataFrame, sales: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    for col in ["store_id", "region_id", "total_sqft", "grocery_sqft"]:
        df[col] = to_int(df[col], f"stores.{col}")
    check_unique(df, "store_id", "stores")
    df["first_opened_date"] = to_date(df["first_opened_date"], "stores.first_opened_date", required=False)
    df["last_remodel_date"] = to_date(df["last_remodel_date"], "stores.last_remodel_date", required=False)

    sale_dates = pd.to_datetime(sales["transaction_date"])
    first_sale = sale_dates.groupby(sales["store_id"]).min()
    years = sale_dates.dt.year.groupby(sales["store_id"]).agg(lambda y: set(y))
    all_years = set(sale_dates.dt.year.unique())

    df["first_sale_date"] = df["store_id"].map(first_sale).dt.date
    df["is_comparable"] = df["store_id"].map(lambda s: years.get(s, set()) == all_years)
    logger.info("Transform stores : %d magasin(s) comparable(s) sur %d", df["is_comparable"].sum(), len(df))
    return df


def transform_products(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df["product_id"] = to_int(df["product_id"], "products.product_id")
    check_unique(df, "product_id", "products")
    for col in ["product_retail_price", "product_cost", "product_weight"]:
        df[col] = to_decimal(df[col], f"products.{col}")
    check_positive(df["product_retail_price"], "products.product_retail_price")
    check_positive(df["product_cost"], "products.product_cost")
    below_cost = df["product_retail_price"] < df["product_cost"]
    if below_cost.any():
        logger.warning("products : %d produit(s) vendu(s) sous le coût", below_cost.sum())

    df["product_sku"] = df["product_sku"].str.strip()
    df["unit_margin"] = (df["product_retail_price"] - df["product_cost"]).round(2)
    df["recyclable"] = flag_to_bool(df["recyclable"])
    df["low_fat"] = flag_to_bool(df["low_fat"])
    return df[["product_id", "product_brand", "product_name", "product_sku", "product_retail_price",
               "product_cost", "unit_margin", "product_weight", "recyclable", "low_fat"]]


def transform_customers(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    for col in ["customer_id", "total_children", "num_children_at_home"]:
        df[col] = to_int(df[col], f"customers.{col}")
    check_unique(df, "customer_id", "customers")

    missing_last = df["last_name"].isna().sum()
    if missing_last:
        logger.warning("customers : %d nom(s) de famille vide(s) remplacé(s) par une chaîne vide", missing_last)
    df["first_name"] = df["first_name"].fillna("").str.strip()
    df["last_name"] = df["last_name"].fillna("").str.strip()
    df["full_name"] = (df["first_name"] + " " + df["last_name"]).str.strip()

    df["birthdate"] = to_date(df["birthdate"], "customers.birthdate", required=False)
    df["acct_open_date"] = to_date(df["acct_open_date"], "customers.acct_open_date", required=False)
    df["homeowner"] = yn_to_bool(df["homeowner"], "customers.homeowner")
    df["has_children"] = df["total_children"] > 0

    unknown_income = set(df["yearly_income"].dropna()) - set(INCOME_ORDER)
    if unknown_income:
        raise DataQualityError(f"customers.yearly_income : tranches inconnues {sorted(unknown_income)}")
    df["yearly_income_order"] = df["yearly_income"].map(INCOME_ORDER).astype("Int64")

    return df[["customer_id", "customer_acct_num", "first_name", "last_name", "full_name", "customer_address",
               "customer_city", "customer_state_province", "customer_postal_code", "customer_country",
               "birthdate", "marital_status", "yearly_income", "yearly_income_order", "gender",
               "total_children", "num_children_at_home", "has_children", "education", "acct_open_date",
               "member_card", "occupation", "homeowner"]]


def prepare_sales(raw_1997: pd.DataFrame, raw_1998: pd.DataFrame) -> pd.DataFrame:
    df = pd.concat([raw_1997, raw_1998], ignore_index=True)
    df["transaction_date"] = to_date(df["transaction_date"], "transactions.transaction_date")
    df["stock_date"] = to_date(df["stock_date"], "transactions.stock_date")
    for col in ["product_id", "customer_id", "store_id", "quantity"]:
        df[col] = to_int(df[col], f"transactions.{col}")
    check_positive(df["quantity"], "transactions.quantity")
    late_stock = (pd.to_datetime(df["stock_date"]) > pd.to_datetime(df["transaction_date"])).sum()
    if late_stock:
        logger.warning("transactions : %d ligne(s) avec stock_date postérieure à la vente", late_stock)
    report_exact_duplicates(df, "transactions")
    return df


def transform_sales(sales: pd.DataFrame, products: pd.DataFrame, customers: pd.DataFrame,
                    stores: pd.DataFrame, calendar: pd.DataFrame) -> pd.DataFrame:
    check_foreign_key(sales, "product_id", products, "product_id", "transactions → products")
    check_foreign_key(sales, "customer_id", customers, "customer_id", "transactions → customers")
    check_foreign_key(sales, "store_id", stores, "store_id", "transactions → stores")
    check_foreign_key(sales, "transaction_date", calendar, "date_key", "transactions → calendar")

    prices = products.set_index("product_id")
    df = sales.copy()
    df["unit_price"] = df["product_id"].map(prices["product_retail_price"])
    df["unit_cost"] = df["product_id"].map(prices["product_cost"])
    df["revenue"] = (df["quantity"] * df["unit_price"]).round(2)
    df["cost"] = (df["quantity"] * df["unit_cost"]).round(2)
    df["profit"] = (df["revenue"] - df["cost"]).round(2)
    return df[["transaction_date", "stock_date", "product_id", "customer_id", "store_id", "quantity",
               "unit_price", "unit_cost", "revenue", "cost", "profit"]]


def transform_returns(raw: pd.DataFrame, products: pd.DataFrame, stores: pd.DataFrame,
                      calendar: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df["return_date"] = to_date(df["return_date"], "returns.return_date")
    for col in ["product_id", "store_id", "quantity"]:
        df[col] = to_int(df[col], f"returns.{col}")
    check_positive(df["quantity"], "returns.quantity")
    check_foreign_key(df, "product_id", products, "product_id", "returns → products")
    check_foreign_key(df, "store_id", stores, "store_id", "returns → stores")
    check_foreign_key(df, "return_date", calendar, "date_key", "returns → calendar")
    report_exact_duplicates(df, "returns")

    df["unit_price"] = df["product_id"].map(products.set_index("product_id")["product_retail_price"])
    df["return_amount"] = (df["quantity"] * df["unit_price"]).round(2)
    return df[["return_date", "product_id", "store_id", "quantity", "unit_price", "return_amount"]]


def transform_all(raw: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    dim_date = transform_calendar(raw["calendar"])
    dim_region = transform_regions(raw["regions"])
    sales = prepare_sales(raw["transactions_1997"], raw["transactions_1998"])
    dim_store = transform_stores(raw["stores"], sales)
    check_foreign_key(dim_store, "region_id", dim_region, "region_id", "stores → regions")
    dim_product = transform_products(raw["products"])
    dim_customer = transform_customers(raw["customers"])
    fact_sales = transform_sales(sales, dim_product, dim_customer, dim_store, dim_date)
    fact_returns = transform_returns(raw["returns"], dim_product, dim_store, dim_date)

    tables = {
        "dim_date": dim_date,
        "dim_region": dim_region,
        "dim_store": dim_store,
        "dim_product": dim_product,
        "dim_customer": dim_customer,
        "fact_sales": fact_sales,
        "fact_returns": fact_returns,
    }
    for name, df in tables.items():
        logger.info("Transform %-13s %8d lignes", name, len(df))
    return tables
