from airflow.sdk import dag, task
from airflow.providers.postgres.hooks.postgres import PostgresHook
from datetime import datetime


@dag(
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    tags=["mart"]
)
def build_mart():

    # =========================
    # 1. CREATE SCHEMA
    # =========================
    @task
    def create_schema():
        hook = PostgresHook(postgres_conn_id="postgres")

        sql = """
        CREATE SCHEMA IF NOT EXISTS mart;
        """

        hook.run(sql)

    # =========================
    # 2. BUILD OVERVIEW TABLE
    # =========================
    @task
    def build_overview():
        hook = PostgresHook(postgres_conn_id="postgres")

        sql = """
        DROP TABLE IF EXISTS mart.overview;

        CREATE TABLE mart.overview AS
        SELECT
            DATE(transaction_date) AS sale_date,
            region,
            productcategoryname,
            transactionchannel,

            ROUND(SUM(transactionamount),2) AS revenue,
            COUNT(*) AS total_transactions,
            COUNT(DISTINCT customerid) AS unique_customers,

            ROUND(SUM(transactionamount) / NULLIF(COUNT(*),0),2) AS average_order_value

        FROM staging.transactions_enriched

        GROUP BY
            DATE(transaction_date),
            region,
            productcategoryname,
            transactionchannel;
        """

        hook.run(sql)

    # =========================
    # 3. BUILD CUSTOMER TABLE
    # =========================
    @task
    def build_customer():
        hook = PostgresHook(postgres_conn_id="postgres")

        sql = """
        DROP TABLE IF EXISTS mart.customer;

        CREATE TABLE mart.customer AS
        SELECT
            customerid,
            fullname,
            gender,
            region,

            COUNT(*) AS total_transactions,
            ROUND(SUM(transactionamount),2) AS total_spent,
            ROUND(AVG(transactionamount),2) AS avg_transaction,

            MIN(transaction_date) AS first_purchase,
            MAX(transaction_date) AS last_purchase

        FROM staging.transactions_enriched

        GROUP BY
            customerid,
            fullname,
            gender,
            region;
        """

        hook.run(sql)

    # =========================
    # 4. BUILD PRODUCT TABLE
    # =========================
    @task
    def build_product():
        hook = PostgresHook(postgres_conn_id="postgres")

        sql = """
        DROP TABLE IF EXISTS mart.product;

        CREATE TABLE mart.product AS
        SELECT
            productname,
            productsubcategoryname,
            productcategoryname,

            ROUND(SUM(transactionamount),2) AS revenue,
            COUNT(*) AS total_sales,
            ROUND(AVG(transactionamount),2) AS avg_sale

        FROM staging.transactions_enriched

        GROUP BY
            productname,
            productsubcategoryname,
            productcategoryname;
        """

        hook.run(sql)

    # =========================
    # DAG FLOW
    # =========================
    schema = create_schema()

    overview = build_overview()
    customer = build_customer()
    product = build_product()

    schema >> [overview, customer, product]


build_mart()