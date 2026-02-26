import pandas as pd

def get_kpi(conn):
    return pd.read_sql("""
        SELECT
            COUNT(*) AS total_products,
            SUM(net_revenue) AS total_revenue,
            AVG(refund_rate) AS avg_refund
        FROM mart.product_performance
    """, conn)

def get_top(conn):
    return pd.read_sql("""
        SELECT productname, net_revenue
        FROM mart.product_performance
        ORDER BY net_revenue DESC
        LIMIT 10
    """, conn)

def get_refund(conn):
    return pd.read_sql("""
        SELECT productname, refund_rate
        FROM mart.product_performance
        ORDER BY refund_rate DESC
        LIMIT 10
    """, conn)

def get_category(conn):
    return pd.read_sql("""
        SELECT productcategoryname, SUM(net_revenue) AS revenue
        FROM mart.product_performance
        GROUP BY productcategoryname
    """, conn)