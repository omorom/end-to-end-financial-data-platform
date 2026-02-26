from flask import Flask, render_template
from db import get_connection

from queries import overview as ov
from queries import customer as cu
from queries import product as pr

app = Flask(__name__)


# =========================
# HELPER
# =========================
def safe_kpi(df):
    if df is None or df.empty:
        return {}
    return df.iloc[0].to_dict()


def safe_records(df):
    if df is None or df.empty:
        return []
    return df.to_dict("records")


# =========================
# OVERVIEW
# =========================
@app.route("/")
def overview():
    conn = get_connection()

    try:
        kpi = safe_kpi(ov.get_kpi(conn))
        sales = safe_records(ov.get_sales(conn))
        category = safe_records(ov.get_category(conn))
        top_product = safe_records(ov.get_top_product(conn))
        refund = safe_records(ov.get_refund_risk(conn))

    except Exception as e:
        print("ERROR OVERVIEW:", e)
        kpi, sales, category, top_product, refund = {}, [], [], [], []

    finally:
        conn.close()

    return render_template(
        "overview.html",
        kpi=kpi,
        sales=sales,
        category=category,
        top_product=top_product,
        refund=refund
    )


# =========================
# CUSTOMER
# =========================
@app.route("/customers")
def customers():
    conn = get_connection()

    try:
        kpi = safe_kpi(cu.get_kpi(conn))
        segment = safe_records(cu.get_segment(conn))
        growth = safe_records(cu.get_growth(conn))

    except Exception as e:
        print("ERROR CUSTOMER:", e)
        kpi, segment, growth = {}, [], []

    finally:
        conn.close()

    return render_template(
        "customer.html",
        kpi=kpi,
        segment=segment,
        growth=growth
    )


# =========================
# PRODUCT
# =========================
@app.route("/products")
def products():
    conn = get_connection()

    try:
        kpi = safe_kpi(pr.get_kpi(conn))
        top = safe_records(pr.get_top(conn))
        refund = safe_records(pr.get_refund(conn))
        category = safe_records(pr.get_category(conn))

    except Exception as e:
        print("ERROR PRODUCT:", e)
        kpi, top, refund, category = {}, [], [], []

    finally:
        conn.close()

    return render_template(
        "product.html",
        kpi=kpi,
        top=top,
        refund=refund,
        category=category
    )


# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)