import mysql.connector
import pandas as pd

def run_query(query):
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="seismic_db"   # <-- CORRECT DB NAME
    )
    df = pd.read_sql(query, conn)
    conn.close()
    return df
