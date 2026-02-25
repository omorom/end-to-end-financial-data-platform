from airflow.sdk import dag, task
from airflow.providers.postgres.hooks.postgres import PostgresHook
from datetime import datetime


@dag(start_date=datetime(2026,1,1), schedule=None, catchup=False, tags=["etl"])
def etl_clean_all_tables():

    @task
    def create_schema():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("CREATE SCHEMA IF NOT EXISTS staging;")

    @task
    def clean_transactions():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS staging.transactions_clean;

        CREATE TABLE staging.transactions_clean AS
        SELECT *
        FROM (
            SELECT
                transactionid,
                accountid,
                TO_DATE(transactiondate, 'MM/DD/YYYY') AS transaction_date,
                transactionamount,
                transactiontype,
                transactionchannel,
                productid,
                ROW_NUMBER() OVER (PARTITION BY transactionid ORDER BY transactiondate DESC) as rn
            FROM raw.transactions_raw
            WHERE status = 'Success'
              AND transactionamount IS NOT NULL
              AND transactiondate IS NOT NULL
              AND accountid IS NOT NULL
              AND transactionamount != 0
        ) t
        WHERE rn = 1;
        """)

    @task
    def clean_customers():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS staging.customers_clean;

        CREATE TABLE staging.customers_clean AS
        SELECT DISTINCT ON (customerid)
            customerid,
            fullname,
            TO_DATE(dob, 'DD/MM/YYYY') AS dob,
            gender,
            region,
            email,
            status,
            TO_DATE(joindate, 'DD/MM/YYYY') AS joindate
        FROM raw.customers_raw
        WHERE customerid IS NOT NULL
          AND dob IS NOT NULL
        ORDER BY customerid;
        """)

    @task
    def clean_accounts():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS staging.accounts_clean;

        CREATE TABLE staging.accounts_clean AS
        SELECT *
        FROM (
            SELECT *,
                  ROW_NUMBER() OVER (PARTITION BY accountid ORDER BY accountid) as rn
            FROM raw.accounts_raw
            WHERE accountid IS NOT NULL
              AND customerid IS NOT NULL
        ) a
        WHERE rn = 1;
        """)

    @task
    def clean_products():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS staging.products_clean;

        CREATE TABLE staging.products_clean AS
        SELECT *
        FROM (
            SELECT *,
                  ROW_NUMBER() OVER (PARTITION BY productid ORDER BY productid) as rn
            FROM raw.products_raw
            WHERE productid IS NOT NULL
        ) p
        WHERE rn = 1;
        """)

    @task
    def clean_subcategory():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS staging.productsubcategory_clean;

        CREATE TABLE staging.productsubcategory_clean AS
        SELECT *
        FROM (
            SELECT *,
                  ROW_NUMBER() OVER (
                      PARTITION BY productsubcategoryid 
                      ORDER BY productcategoryid NULLS LAST
                  ) as rn
            FROM raw.productsubcategory_raw
            WHERE productsubcategoryid IS NOT NULL
        ) s
        WHERE rn = 1;
        """)

    @task
    def clean_category():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS staging.productcategory_clean;

        CREATE TABLE staging.productcategory_clean AS
        SELECT productcategoryid, productcategoryname
        FROM (
            SELECT 
                productcategoryid,
                productcategoryname,
                ROW_NUMBER() OVER (
                    PARTITION BY productcategoryid 
                    ORDER BY productcategoryname NULLS LAST
                ) as rn
            FROM raw.productcategory_raw
            WHERE productcategoryid IS NOT NULL
              AND productcategoryname IS NOT NULL
        ) c
        WHERE rn = 1;
        """)

    start = create_schema()
    tasks = [
        clean_transactions(),
        clean_customers(),
        clean_accounts(),
        clean_products(),
        clean_subcategory(),
        clean_category()
    ]

    start >> tasks


etl_clean_all_tables()