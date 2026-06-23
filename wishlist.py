import streamlit as st
from db import c, conn

def add_to_wishlist(username, item):

    c.execute("""
        INSERT INTO wishlist VALUES (?, ?, ?, ?)
    """, (username, item["title"], item["price"], item["link"]))

    conn.commit()


def show_wishlist(username):

    st.title("❤️ My Wishlist")

    c.execute("SELECT title, price, link FROM wishlist WHERE username=?",
              (username,))

    data = c.fetchall()

    if not data:
        st.info("Wishlist is empty")
        return

    for row in data:
        st.write("🛍️", row[0])
        st.write("💰 ₹", row[1])
        st.markdown(f"[Buy Now]({row[2]})")
        st.divider()