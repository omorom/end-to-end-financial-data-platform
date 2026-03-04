from flask import Blueprint, render_template
from db import get_connection

customer_bp = Blueprint("customer", __name__)

@customer_bp.route("/customers")
def customers():
    conn = get_connection()
    cur = conn.cursor()

    # KPI
    cur.execute("""
        SELECT 
            COUNT(DISTINCT customerid),
            AVG(avg_order_value)
        FROM mart.customer_summary
    """)
    kpi = cur.fetchone()

    # Region revenue + refund
    cur.execute("""
        SELECT region,
               SUM(revenue),
               SUM(net_revenue),
               SUM(refund)
        FROM mart.sales_summary
        GROUP BY 1
    """)
    region = cur.fetchall()

    # Channel
    cur.execute("""
        SELECT region, transactionchannel, SUM(net_revenue)
        FROM mart.sales_summary
        GROUP BY 1,2
    """)
    heatmap = cur.fetchall()

    # Segment
    cur.execute("""
        SELECT customer_segment, COUNT(*)
        FROM mart.customer_summary
        GROUP BY 1
    """)
    segment = cur.fetchall()

    return render_template(
        "customer.html",
        kpi=kpi,
        region=region,
        heatmap=heatmap,
        segment=segment
    )