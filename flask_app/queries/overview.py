from flask import Blueprint, render_template
from db import get_connection

overview_bp = Blueprint("overview", __name__)

@overview_bp.route("/")
def overview():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT month_date, revenue, refund, net_revenue
        FROM mart.sales_monthly
        ORDER BY month_date
    """)
    sales = cur.fetchall()

    cur.execute("""
        SELECT productcategoryname, SUM(net_revenue)
        FROM mart.sales_summary
        GROUP BY 1
    """)
    category = cur.fetchall()

    cur.execute("""
        SELECT productname, net_revenue
        FROM mart.product_performance
        ORDER BY net_revenue DESC
        LIMIT 5
    """)
    top_product = cur.fetchall()

    cur.execute("""
        SELECT productname, refund_rate
        FROM mart.product_performance
        ORDER BY refund_rate DESC
        LIMIT 5
    """)
    refund = cur.fetchall()

    cur.execute("SELECT * FROM mart.kpi_summary")
    kpi = cur.fetchone()

    return render_template(
        "overview.html",
        sales=sales,
        category=category,
        top_product=top_product,
        refund=refund,
        kpi=kpi
    )