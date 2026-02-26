import psycopg2
import pandas as pd

DB_CONFIG = {
    "host": "db",
    "port": 5432,
    "database": "db",
    "user": "db_user",
    "password": "db_password"
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def query_df(sql):
    conn = get_connection()
    try:
        df = pd.read_sql(sql, conn)
        return df
    finally:
        conn.close()