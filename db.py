import sqlite3

conn = sqlite3.connect("users.db", check_same_thread=False)
c = conn.cursor()

# USERS
c.execute("""
CREATE TABLE IF NOT EXISTS users(
    username TEXT PRIMARY KEY,
    password TEXT
)
""")

# WISHLIST
c.execute("""
CREATE TABLE IF NOT EXISTS wishlist(
    username TEXT,
    title TEXT,
    price REAL,
    link TEXT
)
""")
# PRICE HISTORY
c.execute("""
CREATE TABLE IF NOT EXISTS price_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product TEXT,
    price REAL,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()         