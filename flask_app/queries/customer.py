import pandas as pd

def get_kpi(conn):
    return pd.read_sql("""
        SELECT
            COUNT(*) AS total_customers,
            AVG(total_spent) AS avg_spent,
            AVG(total_transactions) AS avg_txn
        FROM mart.customer_summary
    """, conn)

def get_segment(conn):
    return pd.read_sql("""
        SELECT customer_segment, COUNT(*) AS total
        FROM mart.customer_summary
        GROUP BY customer_segment
    """, conn)

def get_growth(conn):
    return pd.read_sql("""
        SELECT month_date, total_customers
        FROM mart.customer_monthly
        ORDER BY month_date
    """, conn)