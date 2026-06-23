import streamlit as st
import requests
import pandas as pd
import os
import sqlite3
import bcrypt
from dotenv import load_dotenv
from wishlist import add_to_wishlist
from price_history import save_price

# -----------------------------
# CONFIG
# -----------------------------
load_dotenv()
API_KEY = os.getenv("SERPAPI_API_KEY")

st.set_page_config(page_title="PricePilot AI", layout="wide")

# =============================
# STEP 1: DATABASE SETUP (FIXED)
# =============================
conn = sqlite3.connect("users.db", check_same_thread=False)
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users(
    username TEXT PRIMARY KEY,
    password TEXT
)
""")

# FIXED HISTORY TABLE (IMPORTANT FOR GRAPH)
c.execute("""
CREATE TABLE IF NOT EXISTS price_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    price REAL,
    time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()

# -----------------------------
# SESSION STATE
# -----------------------------
if "user" not in st.session_state:
    st.session_state.user = None

if "page" not in st.session_state:
    st.session_state.page = "search"

# -----------------------------
# AUTH FUNCTIONS
# -----------------------------
def register_user(username, password):
    hashed_pw = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                  (username, hashed_pw))
        conn.commit()
        return True
    except:
        return False


def login_user(username, password):
    c.execute("SELECT password FROM users WHERE username=?", (username,))
    result = c.fetchone()

    if result:
        stored_password = result[0]

        if isinstance(stored_password, str):
            stored_password = stored_password.encode()

        return bcrypt.checkpw(password.encode(), stored_password)

    return False

# -----------------------------
# LOGIN PAGE
# -----------------------------
def auth_page():

    st.markdown("""
    <div style="
    background: linear-gradient(90deg,#0f172a,#1e293b);
    padding:22px;
    border-radius:12px;
    color:white;
    text-align:center;
    font-size:30px;
    font-weight:bold;
    ">
    🔐 PricePilot AI Login System
    </div>
    """, unsafe_allow_html=True)

    option = st.radio("Select Option", ["Login", "Register"])

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if option == "Register":
        if st.button("Create Account"):
            if register_user(username, password):
                st.success("Account Created ✔ Now Login")
            else:
                st.error("User already exists ❌")

    if option == "Login":
        if st.button("Login"):
            if login_user(username, password):
                st.session_state.user = username
                st.success("Login Successful ✔")
                st.rerun()
            else:
                st.error("Invalid Credentials ❌")

# -----------------------------
# STEP 2: DASHBOARD (FIXED GRAPHS)
# -----------------------------
def show_dashboard():

    st.title("📊 Dashboard")
    st.metric("Logged User", st.session_state.user)
    st.info("Price Analytics Dashboard 🚀")

    try:
        df = pd.read_sql("SELECT * FROM price_history", conn)

        if df.empty:
            st.warning("No data available yet. Search products first.")
            return

        # SAFETY CHECK (IMPORTANT FIX)
        if "time" not in df.columns:
            st.warning("Old database detected. Please delete users.db and restart.")
            return

        df["time"] = pd.to_datetime(df["time"])
        df = df.sort_values("time")

        # LINE CHART
        st.subheader("📈 Price Trend Over Time")
        line_df = df.groupby("time")["price"].mean()
        st.line_chart(line_df)

        # BAR CHART
        st.subheader("📊 Top Products")
        bar_df = df.groupby("title")["price"].mean().sort_values(ascending=False).head(10)
        st.bar_chart(bar_df)

    except Exception as e:
        st.error(f"Dashboard error: {e}")
# -----------------------------
# HISTORY PAGE
# -----------------------------
def show_history():

    st.title("📈 Price History")

    try:
        df = pd.read_sql("SELECT * FROM price_history", conn)
        st.dataframe(df)
    except:
        st.warning("No history yet")

# -----------------------------
# MAIN SEARCH PAGE
# -----------------------------
def search_page():

    st.sidebar.success(f"Logged in as {st.session_state.user}")

    if st.sidebar.button("Logout"):
        st.session_state.user = None
        st.rerun()

    # NAV
    st.sidebar.markdown("## 📌 Menu")

    if st.sidebar.button("🔍 Search"):
        st.session_state.page = "search"

    if st.sidebar.button("📊 Dashboard"):
        st.session_state.page = "dashboard"

    if st.sidebar.button("📈 History"):
        st.session_state.page = "history"

    if st.session_state.page == "dashboard":
        show_dashboard()
        return

    if st.session_state.page == "history":
        show_history()
        return

    # HEADER
    st.markdown("""
    <div style="
    background: linear-gradient(90deg,#0f172a,#1e293b);
    padding:22px;
    border-radius:12px;
    color:white;
    text-align:center;
    font-size:30px;
    font-weight:bold;
    ">
    🛒 PricePilot AI — AI Price Comparison Engine
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2,1,1])

    with col1:
        query = st.text_input("Search Product")

    with col2:
        sort_by = st.selectbox("Sort By", ["Relevance", "Low Price", "High Price"])

    with col3:
        min_rating = st.slider("Min Rating", 0.0, 5.0, 0.0)

    if st.button("Search Deals 🚀"):

        url = "https://serpapi.com/search.json"

        params = {
            "engine": "google_shopping",
            "q": query,
            "api_key": API_KEY
        }

        data = requests.get(url, params=params).json()
        results = data.get("shopping_results", [])

        products = []

        for item in results:

            title = item.get("title", "No Title")
            store = item.get("source", "Unknown Store")
            rating = item.get("rating", 0)

            price_raw = item.get("price", "0")
            price_clean = price_raw.replace("₹", "").replace("$", "").replace(",", "")

            try:
                price = float(price_clean)
            except:
                price = 0

            # STEP 3: SAVE PRICE (FIXED)
            try:
                save_price(title, price)
            except:
                pass

            image = item.get("thumbnail") or item.get("image")
            link = item.get("link") or f"https://www.google.com/search?q={title}"

            products.append({
                "title": title,
                "price": price,
                "store": store,
                "rating": rating,
                "image": image,
                "link": link
            })

        df = pd.DataFrame(products)

        st.subheader("🛍️ Products")

        cols = st.columns(3)

        for i in range(len(df)):

            item = df.iloc[i]

            with cols[i % 3]:
                st.image(item["image"], width=200)
                st.write(item["title"])
                st.write(f"₹{item['price']}")
                st.markdown(f"[Buy Now]({item['link']})")

                if st.button(f"❤️ Wishlist {i}"):
                    add_to_wishlist(st.session_state.user, item)
                    st.success("Added ✔")

# -----------------------------
# APP FLOW
# -----------------------------
if st.session_state.user is None:
    auth_page()
else:
    search_page()