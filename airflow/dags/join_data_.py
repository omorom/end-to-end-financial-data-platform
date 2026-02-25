from airflow.sdk import dag, task
from airflow.providers.postgres.hooks.postgres import PostgresHook
from datetime import datetime


@dag(start_date=datetime(2026,1,1), schedule=None, catchup=False, tags=["etl"])
def join_data():

    @task
    def create_enriched():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS staging.transactions_enriched;

        CREATE TABLE staging.transactions_enriched AS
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

    create_enriched()


join_data()