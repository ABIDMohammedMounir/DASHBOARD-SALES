DROP SCHEMA IF EXISTS maven_market CASCADE;
CREATE SCHEMA maven_market;
SET search_path TO maven_market;


CREATE TABLE dim_date (
    date_key        DATE        PRIMARY KEY,
    year            SMALLINT    NOT NULL,
    quarter         SMALLINT    NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month           SMALLINT    NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name      VARCHAR(10) NOT NULL,
    year_month      CHAR(7)     NOT NULL,
    week_of_year    SMALLINT    NOT NULL,
    day_of_week     SMALLINT    NOT NULL CHECK (day_of_week BETWEEN 1 AND 7),
    day_name        VARCHAR(10) NOT NULL,
    is_weekend      BOOLEAN     NOT NULL
);

CREATE TABLE dim_region (
    region_id       INTEGER     PRIMARY KEY,
    sales_district  VARCHAR(50) NOT NULL,
    sales_region    VARCHAR(50) NOT NULL
);

CREATE TABLE dim_store (
    store_id             INTEGER      PRIMARY KEY,
    region_id            INTEGER      NOT NULL REFERENCES dim_region (region_id),
    store_type           VARCHAR(30)  NOT NULL,
    store_name           VARCHAR(50)  NOT NULL,
    store_street_address VARCHAR(100),
    store_city           VARCHAR(50)  NOT NULL,
    store_state          VARCHAR(50)  NOT NULL,
    store_country        VARCHAR(30)  NOT NULL,
    store_phone          VARCHAR(20),
    first_opened_date    DATE,
    last_remodel_date    DATE,
    total_sqft           INTEGER,
    grocery_sqft         INTEGER,
    first_sale_date      DATE,
    is_comparable        BOOLEAN      NOT NULL
);

CREATE TABLE dim_product (
    product_id           INTEGER       PRIMARY KEY,
    product_brand        VARCHAR(50)   NOT NULL,
    product_name         VARCHAR(100)  NOT NULL,
    product_sku          VARCHAR(20)   NOT NULL,
    product_retail_price NUMERIC(10,2) NOT NULL CHECK (product_retail_price > 0),
    product_cost         NUMERIC(10,2) NOT NULL CHECK (product_cost > 0),
    unit_margin          NUMERIC(10,2) NOT NULL,
    product_weight       NUMERIC(10,2),
    recyclable           BOOLEAN       NOT NULL,
    low_fat              BOOLEAN       NOT NULL
);

CREATE TABLE dim_customer (
    customer_id             INTEGER      PRIMARY KEY,
    customer_acct_num       VARCHAR(20)  NOT NULL,
    first_name              VARCHAR(50)  NOT NULL,
    last_name               VARCHAR(50)  NOT NULL,
    full_name               VARCHAR(101) NOT NULL,
    customer_address        VARCHAR(100),
    customer_city           VARCHAR(50),
    customer_state_province VARCHAR(50),
    customer_postal_code    VARCHAR(20),
    customer_country        VARCHAR(30)  NOT NULL,
    birthdate               DATE,
    marital_status          CHAR(1),
    yearly_income           VARCHAR(20),
    yearly_income_order     SMALLINT,
    gender                  CHAR(1),
    total_children          SMALLINT,
    num_children_at_home    SMALLINT,
    has_children            BOOLEAN      NOT NULL,
    education               VARCHAR(50),
    acct_open_date          DATE,
    member_card             VARCHAR(20),
    occupation              VARCHAR(50),
    homeowner               BOOLEAN
);


CREATE TABLE fact_sales (
    sales_id         BIGINT        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    transaction_date DATE          NOT NULL REFERENCES dim_date (date_key),
    stock_date       DATE          NOT NULL,
    product_id       INTEGER       NOT NULL REFERENCES dim_product (product_id),
    customer_id      INTEGER       NOT NULL REFERENCES dim_customer (customer_id),
    store_id         INTEGER       NOT NULL REFERENCES dim_store (store_id),
    quantity         SMALLINT      NOT NULL CHECK (quantity > 0),
    unit_price       NUMERIC(10,2) NOT NULL,
    unit_cost        NUMERIC(10,2) NOT NULL,
    revenue          NUMERIC(12,2) NOT NULL,
    cost             NUMERIC(12,2) NOT NULL,
    profit           NUMERIC(12,2) NOT NULL
);

CREATE TABLE fact_returns (
    return_id      BIGINT        GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    return_date    DATE          NOT NULL REFERENCES dim_date (date_key),
    product_id     INTEGER       NOT NULL REFERENCES dim_product (product_id),
    store_id       INTEGER       NOT NULL REFERENCES dim_store (store_id),
    quantity       SMALLINT      NOT NULL CHECK (quantity > 0),
    unit_price     NUMERIC(10,2) NOT NULL,
    return_amount  NUMERIC(12,2) NOT NULL
);

CREATE INDEX ix_sales_date     ON fact_sales (transaction_date);
CREATE INDEX ix_sales_product  ON fact_sales (product_id);
CREATE INDEX ix_sales_store    ON fact_sales (store_id);
CREATE INDEX ix_sales_customer ON fact_sales (customer_id);
CREATE INDEX ix_returns_date   ON fact_returns (return_date);
CREATE INDEX ix_returns_prod   ON fact_returns (product_id);
CREATE INDEX ix_returns_store  ON fact_returns (store_id);
