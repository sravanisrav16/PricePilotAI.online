import streamlit as st
import pandas as pd
from db import c, conn

# SAVE FUNCTION
def save_price(product, price):
    c.execute("""
        INSERT INTO price_history (product, price)
        VALUES (?, ?)
    """, (product, price))
    conn.commit()


# HISTORY + GRAPH
def show_price_history():

    st.title("📊 Price History")

    df = pd.read_sql("SELECT * FROM price_history", conn)

    if df.empty:
        st.info("No history yet")
        return

    # FIX COLUMN NAME ISSUE
    df.rename(columns={"timestamp": "time"}, inplace=True)

    df["time"] = pd.to_datetime(df["time"])
    df = df.sort_values("time")

    st.subheader("📈 Price Trend")

    st.line_chart(df.groupby("time")["price"].mean())

    st.subheader("📊 Data")
    st.dataframe(df)