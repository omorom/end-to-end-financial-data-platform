from flask import Blueprint, render_template
from db import get_connection

overview_bp = Blueprint("overview", __name__)

@overview_bp.route("/")
def overview():
    conn = get_connection()
    cur = conn.cursor()

    # ======================
    # 1. TIME SERIES (ใช้กับ chart)
    # ======================
    cur.execute("""
        SELECT 
            month_date,
            COALESCE(revenue,0),
            COALESCE(refund,0),
            COALESCE(net_revenue,0),
            COALESCE(total_transactions,0),
            COALESCE(revenue_growth_pct,0)
        FROM mart.sales_monthly
        ORDER BY month_date
    """)
    sales = cur.fetchall()

    # ======================
    # 2. KPI (aggregate)
    # ======================
    cur.execute("""
        SELECT 
            COALESCE(SUM(revenue),0),
            COALESCE(SUM(net_revenue),0),
            COALESCE(SUM(total_transactions),0),
            COALESCE(SUM(refund),0),
            COALESCE(SUM(refund)/NULLIF(SUM(revenue),0),0),
            COALESCE(AVG(net_revenue),0)
        FROM mart.sales_monthly
    """)
    kpi = cur.fetchone()

    # กัน edge case (ไม่มี data เลย)
    if not kpi:
        kpi = (0,0,0,0,0,0)

    return render_template(
        "overview.html",
        sales=sales,
        kpi=kpi
    )