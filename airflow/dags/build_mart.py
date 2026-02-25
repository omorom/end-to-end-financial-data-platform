from airflow.sdk import dag, task
from airflow.providers.postgres.hooks.postgres import PostgresHook
from datetime import datetime


@dag(start_date=datetime(2026,1,1), schedule=None, catchup=False, tags=["mart"])
def build_mart():

    # =========================
    # 1. Create Schema
    # =========================
    @task
    def create_schema():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("CREATE SCHEMA IF NOT EXISTS mart;")

    # =========================
    # 2. SALES MART
    # =========================
    @task
    def build_sales_summary():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS mart.sales_summary;

        CREATE TABLE mart.sales_summary AS
        SELECT
            DATE_TRUNC('month', transaction_date)::date AS month_date,
            TO_CHAR(DATE_TRUNC('month', transaction_date), 'YYYY-MM') AS month_label,
            EXTRACT(YEAR FROM transaction_date) AS year,
            EXTRACT(MONTH FROM transaction_date) AS month_num,

            region,
            productcategoryname,
            transactionchannel,

            ROUND(SUM(CASE WHEN transactionamount > 0 THEN transactionamount ELSE 0 END)::numeric, 2) AS revenue,

            ROUND(ABS(SUM(CASE WHEN transactionamount < 0 THEN transactionamount ELSE 0 END))::numeric, 2) AS refund,

            ROUND(
                (
                    SUM(CASE WHEN transactionamount > 0 THEN transactionamount ELSE 0 END)
                    +
                    SUM(CASE WHEN transactionamount < 0 THEN transactionamount ELSE 0 END)
                )::numeric,
            2) AS net_revenue,

            COUNT(*) AS total_transactions,

            COALESCE(
                ROUND(
                    AVG(CASE WHEN transactionamount > 0 THEN transactionamount END)::numeric,
                2),
            0) AS aov

        FROM staging.transactions_enriched
        GROUP BY 1,2,3,4,5,6,7;
        """)

    # =========================
    # 3. CUSTOMER MART
    # =========================
    @task
    def build_customer_summary():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS mart.customer_summary;

        CREATE TABLE mart.customer_summary AS
        SELECT
            customerid,
            fullname,
            region,

            COUNT(*) AS total_transactions,

            ROUND(SUM(CASE WHEN transactionamount > 0 THEN transactionamount ELSE 0 END)::numeric, 2) AS total_spent,

            COALESCE(
                ROUND(
                    AVG(CASE WHEN transactionamount > 0 THEN transactionamount END)::numeric,
                2),
            0) AS avg_order_value,

            MIN(transaction_date) AS first_purchase_date,
            MAX(transaction_date) AS last_purchase_date,

            CASE 
                WHEN COUNT(*) = 1 THEN 1 ELSE 0
            END AS is_one_time_customer

        FROM staging.transactions_enriched
        GROUP BY 1,2,3;
        """)

    # =========================
    # 4. PRODUCT MART
    # =========================
    @task
    def build_product_performance():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS mart.product_performance;

        CREATE TABLE mart.product_performance AS
        SELECT
            productname,
            productcategoryname,

            COUNT(*) AS total_transactions,

            ROUND(SUM(CASE WHEN transactionamount > 0 THEN transactionamount ELSE 0 END)::numeric, 2) AS revenue,
            ROUND(ABS(SUM(CASE WHEN transactionamount < 0 THEN transactionamount ELSE 0 END))::numeric, 2) AS refund,

            ROUND(SUM(transactionamount)::numeric, 2) AS net_revenue,

            COALESCE(
                ROUND(
                    AVG(CASE WHEN transactionamount > 0 THEN transactionamount END)::numeric,
                2),
            0) AS avg_revenue,

            RANK() OVER (ORDER BY SUM(transactionamount) DESC) AS revenue_rank

        FROM staging.transactions_enriched
        GROUP BY 1,2;
        """)

    # =========================
    # 5. KPI SUMMARY
    # =========================
    @task
    def build_kpi_summary():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS mart.kpi_summary;

        CREATE TABLE mart.kpi_summary AS
        SELECT
            ROUND(SUM(CASE WHEN transactionamount > 0 THEN transactionamount ELSE 0 END)::numeric, 2) AS total_revenue,

            ROUND(ABS(SUM(CASE WHEN transactionamount < 0 THEN transactionamount ELSE 0 END))::numeric, 2) AS total_refund,

            ROUND(SUM(transactionamount)::numeric, 2) AS net_revenue,

            COUNT(*) AS total_transactions,

            COALESCE(
                ROUND(
                    AVG(CASE WHEN transactionamount > 0 THEN transactionamount END)::numeric,
                2),
            0) AS aov,

            COUNT(DISTINCT customerid) AS total_customers

        FROM staging.transactions_enriched;
        """)

    # =========================
    # FLOW
    # =========================
    start = create_schema()

    sales = build_sales_summary()
    customer = build_customer_summary()
    product = build_product_performance()
    kpi = build_kpi_summary()

    start >> [sales, customer, product, kpi]


build_mart()