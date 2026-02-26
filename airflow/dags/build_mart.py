from airflow.sdk import dag, task
from airflow.providers.postgres.hooks.postgres import PostgresHook
from datetime import datetime


@dag(start_date=datetime(2026,1,1), schedule=None, catchup=False, tags=["mart"])
def build_mart():

    @task
    def create_schema():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("CREATE SCHEMA IF NOT EXISTS mart;")

    @task
    def check_staging():
        hook = PostgresHook(postgres_conn_id="postgres")
        result = hook.get_first("SELECT COUNT(*) FROM staging.transactions_enriched")
        if result[0] == 0:
            raise ValueError("No data in staging")

    # =========================
    # 1. SALES MONTHLY
    # =========================
    @task
    def build_sales_monthly():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS mart.sales_monthly;

        CREATE TABLE mart.sales_monthly AS
        WITH base AS (
            SELECT
                DATE_TRUNC('month', transaction_date)::date AS month_date,

                SUM(CASE WHEN transactionamount > 0 THEN transactionamount ELSE 0 END) AS revenue,
                SUM(CASE WHEN transactionamount < 0 THEN ABS(transactionamount) ELSE 0 END) AS refund,
                SUM(transactionamount) AS net_revenue

            FROM staging.transactions_enriched
            GROUP BY 1
        )
        SELECT
            month_date,
            ROUND(revenue::numeric,2) AS revenue,
            ROUND(refund::numeric,2) AS refund,
            ROUND(net_revenue::numeric,2) AS net_revenue,

            -- แก้ float เพี้ยน
            ROUND(
                LAG(net_revenue) OVER (ORDER BY month_date)::numeric
            ,2) AS prev_revenue,

            CASE 
                WHEN LAG(net_revenue) OVER (ORDER BY month_date) <= 0 THEN 0
                ELSE ROUND(
                    (
                        (net_revenue - LAG(net_revenue) OVER (ORDER BY month_date))
                        / LAG(net_revenue) OVER (ORDER BY month_date)
                    )::numeric
                ,2)
            END AS revenue_growth_pct

        FROM base;
        """)

    # =========================
    # 2. SALES SUMMARY
    # =========================
    @task
    def build_sales_summary():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS mart.sales_summary;

        CREATE TABLE mart.sales_summary AS
        SELECT
            DATE_TRUNC('month', transaction_date)::date AS month_date,
            region,
            productcategoryname,
            transactionchannel,

            ROUND(SUM(CASE WHEN transactionamount > 0 THEN transactionamount ELSE 0 END)::numeric,2) AS revenue,
            ROUND(SUM(CASE WHEN transactionamount < 0 THEN ABS(transactionamount) ELSE 0 END)::numeric,2) AS refund,
            ROUND(SUM(transactionamount)::numeric,2) AS net_revenue,

            COUNT(*) AS total_transactions

        FROM staging.transactions_enriched
        GROUP BY 1,2,3,4;
        """)

    # =========================
    # 3. CUSTOMER SUMMARY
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

            COUNT(DISTINCT transactionid) AS total_transactions,
            ROUND(SUM(transactionamount)::numeric,2) AS total_spent,
            ROUND(AVG(transactionamount)::numeric,2) AS avg_order_value,

            CASE 
                WHEN SUM(transactionamount) > 200000 THEN 'High Value'
                WHEN SUM(transactionamount) > 100000 THEN 'Medium Value'
                ELSE 'Low Value'
            END AS customer_segment

        FROM staging.transactions_enriched
        GROUP BY 1,2,3;
        """)

    # =========================
    # 4. CUSTOMER MONTHLY
    # =========================
    @task
    def build_customer_monthly():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS mart.customer_monthly;

        CREATE TABLE mart.customer_monthly AS
        SELECT
            DATE_TRUNC('month', transaction_date)::date AS month_date,
            COUNT(DISTINCT customerid) AS total_customers
        FROM staging.transactions_enriched
        GROUP BY 1;
        """)

    # =========================
    # 5. PRODUCT PERFORMANCE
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

            ROUND(SUM(CASE WHEN transactionamount > 0 THEN transactionamount ELSE 0 END)::numeric,2) AS revenue,
            ROUND(SUM(CASE WHEN transactionamount < 0 THEN ABS(transactionamount) ELSE 0 END)::numeric,2) AS refund,

            COUNT(CASE WHEN transactionamount < 0 THEN 1 END) AS refund_count,

            ROUND(
                (
                    COUNT(CASE WHEN transactionamount < 0 THEN 1 END)::numeric
                    / COUNT(*) * 100
                )
            ,2) AS refund_rate,

            ROUND(SUM(transactionamount)::numeric,2) AS net_revenue,
            ROUND(AVG(transactionamount)::numeric,2) AS avg_revenue,

            RANK() OVER (ORDER BY SUM(transactionamount) DESC) AS revenue_rank

        FROM staging.transactions_enriched
        GROUP BY 1,2;
        """)

    # =========================
    # 6. KPI SUMMARY
    # =========================
    @task
    def build_kpi_summary():
        hook = PostgresHook(postgres_conn_id="postgres")
        hook.run("""
        DROP TABLE IF EXISTS mart.kpi_summary;

        CREATE TABLE mart.kpi_summary AS
        SELECT
            ROUND(SUM(transactionamount)::numeric,2) AS total_revenue,
            COUNT(*) AS total_transactions,
            ROUND(AVG(transactionamount)::numeric,2) AS aov,
            COUNT(DISTINCT customerid) AS total_customers,
            ROUND((SUM(transactionamount) / COUNT(DISTINCT customerid))::numeric,2) AS arpu
        FROM staging.transactions_enriched;
        """)

    start = create_schema()
    check = check_staging()

    sales_m = build_sales_monthly()
    sales = build_sales_summary()
    cust = build_customer_summary()
    cust_m = build_customer_monthly()
    prod = build_product_performance()
    kpi = build_kpi_summary()

    start >> check >> [sales_m, sales, cust, cust_m, prod, kpi]


build_mart()