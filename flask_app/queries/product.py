from flask import Blueprint, render_template
from db import get_connection

product_bp = Blueprint("product", __name__)

@product_bp.route("/products")
def products():
    conn = get_connection()
    cur = conn.cursor()

    # main table
    cur.execute("""
        SELECT productname,
               productcategoryname,
               total_transactions,
               net_revenue,
               refund_rate
        FROM mart.product_performance
    """)
    product = cur.fetchall()

    # KPI
    cur.execute("""
        SELECT 
            MAX(net_revenue),
            MAX(refund_rate),
            AVG(net_revenue),
            AVG(refund_rate)
        FROM mart.product_performance
    """)
    kpi = cur.fetchone()

    return render_template(
        "product.html",
        product=product,
        kpi=kpi
    )