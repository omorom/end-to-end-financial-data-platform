from airflow.sdk import dag, task
from airflow.providers.postgres.hooks.postgres import PostgresHook
from datetime import datetime


@dag(start_date=datetime(2026,1,1), schedule=None, catchup=False, tags=["etl"])
def join_data():

    # =========================
    # 1. CREATE TABLE (ครั้งแรก)
    # =========================
    @task
    def create_table():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        CREATE TABLE IF NOT EXISTS staging.transactions_enriched (
            transactionid TEXT,
            transaction_date TIMESTAMP,
            transactionamount NUMERIC,
            transactionchannel TEXT,

            customerid TEXT,
            fullname TEXT,
            gender TEXT,
            region TEXT,

            productname TEXT,
            productsubcategoryname TEXT,
            productcategoryname TEXT
        );
        """)

    # =========================
    # 2. CHECK SOURCE DATA
    # =========================
    @task
    def check_source():
        hook = PostgresHook(postgres_conn_id="postgres")

        result = hook.get_first("""
            SELECT COUNT(*) FROM staging.transactions_clean
        """)

        if result[0] == 0:
            raise ValueError("No data in transactions_clean")

    # =========================
    # 3. LOAD ENRICHED DATA
    # =========================
    @task
    def load_enriched():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        TRUNCATE TABLE staging.transactions_enriched;

        INSERT INTO staging.transactions_enriched
        SELECT
            t.transactionid,
            t.transaction_date,
            t.transactionamount,
            t.transactionchannel,

            c.customerid,
            c.fullname,
            c.gender,
            c.region,

            p.productname,
            ps.productsubcategoryname,
            pc.productcategoryname

        FROM staging.transactions_clean t

        LEFT JOIN staging.accounts_clean a 
            ON t.accountid = a.accountid

        LEFT JOIN staging.customers_clean c 
            ON a.customerid = c.customerid

        LEFT JOIN staging.products_clean p 
            ON t.productid = p.productid

        LEFT JOIN staging.productsubcategory_clean ps
            ON p.productsubcategoryid = ps.productsubcategoryid

        LEFT JOIN staging.productcategory_clean pc
            ON ps.productcategoryid = pc.productcategoryid;
        """)

    # =========================
    # FLOW
    # =========================
    start = create_table()
    check = check_source()
    load = load_enriched()

    start >> check >> load


join_data()