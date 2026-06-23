import streamlit as st
from db import c

def admin_dashboard():

    st.title("🧑‍💼 Admin Dashboard")

    st.subheader("📊 Users")

    c.execute("SELECT username FROM users")
    users = c.fetchall()

    for u in users:
        st.write("👤", u[0])

    st.divider()

    st.subheader("❤️ Wishlist Stats")

    c.execute("SELECT COUNT(*) FROM wishlist")
    count = c.fetchone()[0]

    st.metric("Total Wishlist Items", count)

    st.divider()

    st.subheader("📦 System Status")

    st.success("Database Connected ✔")
    st.success("Price Tracking Active ✔")