import datetime as dt

import pandas as pd
import pytest

from etl.exceptions import DataQualityError
from etl.transform import (
    flag_to_bool,
    prepare_sales,
    to_date,
    transform_calendar,
    transform_customers,
    transform_products,
    transform_returns,
    transform_sales,
    transform_stores,
)


def raw(rows: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(rows, dtype=str)


@pytest.fixture
def products():
    return transform_products(raw([
        {"product_id": "1", "product_brand": "A", "product_name": "A juice", "product_sku": "0123",
         "product_retail_price": "2.50", "product_cost": "1.00", "product_weight": "5", "recyclable": "1",
         "low_fat": None},
        {"product_id": "2", "product_brand": "B", "product_name": "B bread", "product_sku": "0456",
         "product_retail_price": "1.20", "product_cost": "0.40", "product_weight": "3", "recyclable": None,
         "low_fat": "1"},
    ]))


@pytest.fixture
def calendar():
    return transform_calendar(raw([{"date": "1/1/1997"}, {"date": "1/2/1997"}]))


def test_to_date_us_format():
    assert to_date(pd.Series(["1/2/1997"]), "d").iloc[0] == dt.date(1997, 1, 2)


def test_to_date_rejects_invalid_value():
    with pytest.raises(DataQualityError, match="invalide"):
        to_date(pd.Series(["31/12/1997"]), "d")


def test_flag_to_bool_empty_means_false():
    assert flag_to_bool(pd.Series(["1", None], dtype=str)).tolist() == [True, False]


def test_calendar_derived_columns(calendar):
    first = calendar.iloc[0]
    assert (first.year, first.quarter, first.month, first.year_month) == (1997, 1, 1, "1997-01")
    assert first.day_name == "Wednesday" and not first.is_weekend


def test_calendar_rejects_missing_day():
    with pytest.raises(DataQualityError, match="manquant"):
        transform_calendar(raw([{"date": "1/1/1997"}, {"date": "1/3/1997"}]))


def test_products_types_and_margin(products):
    first = products.iloc[0]
    assert first.product_sku == "0123"
    assert first.unit_margin == 1.50
    assert bool(first.recyclable) and not bool(first.low_fat)


def test_products_rejects_duplicate_key():
    row = {"product_id": "1", "product_brand": "A", "product_name": "x", "product_sku": "1",
           "product_retail_price": "1", "product_cost": "0.5", "product_weight": "1", "recyclable": None,
           "low_fat": None}
    with pytest.raises(DataQualityError, match="double"):
        transform_products(raw([row, row]))


def test_customers_missing_last_name_and_flags():
    base = {"customer_id": "1", "customer_acct_num": "0012", "first_name": "Robert", "last_name": None,
            "customer_address": "x", "customer_city": "x", "customer_state_province": "x",
            "customer_postal_code": "01234", "customer_country": "USA", "birthdate": "8/26/1961",
            "marital_status": "M", "yearly_income": "$30K - $50K", "gender": "M", "total_children": "0",
            "num_children_at_home": "0", "education": "x", "acct_open_date": "9/10/1991",
            "member_card": "Bronze", "occupation": "x", "homeowner": "Y"}
    c = transform_customers(raw([base])).iloc[0]
    assert c.full_name == "Robert" and c.last_name == ""
    assert c.customer_postal_code == "01234"
    assert not c.has_children and c.homeowner and c.yearly_income_order == 2


def test_stores_comparable_flag():
    sales = pd.DataFrame({"store_id": [1, 1, 2],
                          "transaction_date": [dt.date(1997, 1, 5), dt.date(1998, 1, 5), dt.date(1998, 2, 1)]})
    store = {"region_id": "10", "store_type": "x", "store_name": "x", "store_street_address": "x",
             "store_city": "x", "store_state": "x", "store_country": "USA", "store_phone": "x",
             "first_opened_date": "1/1/1980", "last_remodel_date": None, "total_sqft": "1", "grocery_sqft": "1"}
    s = transform_stores(raw([{**store, "store_id": "1"}, {**store, "store_id": "2"}]), sales)
    assert s.is_comparable.tolist() == [True, False]
    assert s.first_sale_date.tolist() == [dt.date(1997, 1, 5), dt.date(1998, 2, 1)]


def tx(**overrides):
    row = {"transaction_date": "1/1/1997", "stock_date": "12/30/1996", "product_id": "1",
           "customer_id": "1", "store_id": "1", "quantity": "2"}
    return {**row, **overrides}


def test_sales_amounts_and_duplicates_kept(products, calendar):
    sales = prepare_sales(raw([tx(), tx()]), raw([tx(product_id="2", quantity="3")]))
    customers = pd.DataFrame({"customer_id": [1]})
    stores = pd.DataFrame({"store_id": [1]})
    fact = transform_sales(sales, products, customers, stores, calendar)
    assert len(fact) == 3
    assert fact.revenue.tolist() == [5.0, 5.0, 3.6]
    assert round(fact.profit.sum(), 2) == round(5.0 + 5.0 + 3.6 - (2 + 2 + 1.2), 2)


def test_sales_rejects_orphan_product(products, calendar):
    sales = prepare_sales(raw([tx(product_id="99")]), raw([tx()]))
    with pytest.raises(DataQualityError, match="products"):
        transform_sales(sales, products, pd.DataFrame({"customer_id": [1]}),
                        pd.DataFrame({"store_id": [1]}), calendar)


def test_sales_rejects_non_positive_quantity():
    with pytest.raises(DataQualityError, match="négative"):
        prepare_sales(raw([tx(quantity="0")]), raw([tx()]))


def test_returns_valued_at_retail_price(products, calendar):
    r = transform_returns(raw([{"return_date": "1/2/1997", "product_id": "1", "store_id": "1", "quantity": "2"}]),
                          products, pd.DataFrame({"store_id": [1]}), calendar)
    assert r.return_amount.iloc[0] == 5.0
