import hashlib
import hmac
import os
import mysql
from datetime import date

import pandas as pd
import streamlit as st

DB_FILE = "expenses.db"
CATEGORIES = ["Food", "Travel", "Bills", "Shopping", "Health", "Other"]

st.set_page_config(page_title="Expense Tracker", page_icon="💰")


# ---------- Database helpers ----------
def run(query, params=(), fetch=False):
    conn = mysql.connect(DB_FILE)
    try:
        cur = conn.execute(query, params)
        rows = cur.fetchall() if fetch else None
        conn.commit()
        return rows
    finally:
        conn.close()


def init_db():
    run(
        """CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL
        )"""
    )
    run(
        """CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL
        )"""
    )


# ---------- Password / account helpers ----------
def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode(), salt, 200_000
    ).hex()


def create_user(username, password):
    salt = os.urandom(16)
    try:
        run(
            "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
            (username, hash_password(password, salt), salt.hex()),
        )
        return True
    except mysql.IntegrityError:
        return False  # username already taken


def check_login(username, password):
    rows = run(
        "SELECT id, password_hash, salt FROM users WHERE username = ?",
        (username,),
        fetch=True,
    )
    if not rows:
        return None
    user_id, stored_hash, salt_hex = rows[0]
    new_hash = hash_password(password, bytes.fromhex(salt_hex))
    if hmac.compare_digest(new_hash, stored_hash):
        return user_id
    return None


# ---------- Expense helpers ----------
def add_expense(user_id, d, name, category, amount):
    run(
        "INSERT INTO expenses (user_id, date, name, category, amount) VALUES (?, ?, ?, ?, ?)",
        (user_id, d.isoformat(), name, category, amount),
    )


def get_expenses(user_id):
    rows = run(
        "SELECT id, date, name, category, amount FROM expenses WHERE user_id = ? ORDER BY date DESC, id DESC",
        (user_id,),
        fetch=True,
    )
    return pd.DataFrame(rows, columns=["id", "Date", "Name", "Category", "Amount"])


def delete_expense(user_id, expense_id):
    run(
        "DELETE FROM expenses WHERE id = ? AND user_id = ?",
        (expense_id, user_id),
    )


# ---------- Login / Signup page ----------
def auth_page():
    st.title("💰 Expense Tracker")
    st.write("Login or create a new account to track your expenses.")
    tab_login, tab_signup = st.tabs(["Login", "Sign up"])

    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            login_clicked = st.form_submit_button("Login")
        if login_clicked:
            user_id = check_login(username.strip(), password)
            if user_id is None:
                st.error("Wrong username or password.")
            else:
                st.session_state.user_id = user_id
                st.session_state.username = username.strip()
                st.rerun()

    with tab_signup:
        with st.form("signup_form"):
            new_user = st.text_input("Choose a username")
            new_pass = st.text_input("Choose a password", type="password")
            confirm = st.text_input("Confirm password", type="password")
            signup_clicked = st.form_submit_button("Create account")
        if signup_clicked:
            if len(new_user.strip()) < 3:
                st.error("Username must be at least 3 characters.")
            elif len(new_pass) < 6:
                st.error("Password must be at least 6 characters.")
            elif new_pass != confirm:
                st.error("Passwords do not match.")
            elif create_user(new_user.strip(), new_pass):
                st.success("Account created! Now go to the Login tab.")
            else:
                st.error("This username is already taken.")


# ---------- Main expense tracker page ----------
def tracker_page():
    user_id = st.session_state.user_id
    st.title("💰 Expense Tracker")

    with st.sidebar:
        st.write(f"Logged in as **{st.session_state.username}**")
        if st.button("Logout"):
            st.session_state.clear()
            st.rerun()

        st.header("Add expense")
        with st.form("add_form", clear_on_submit=True):
            d = st.date_input("Date", date.today())
            name = st.text_input("Name")
            category = st.selectbox("Category", CATEGORIES)
            amount = st.number_input("Amount (₹)", min_value=0.0, step=10.0)
            submitted = st.form_submit_button("Add")

        if submitted:
            if name.strip() == "" or amount <= 0:
                st.error("Enter a name and an amount greater than 0.")
            else:
                add_expense(user_id, d, name.strip(), category, amount)
                st.success("Expense added!")

    df = get_expenses(user_id)

    if df.empty:
        st.info("No expenses yet. Add one from the sidebar.")
        return

    col1, col2 = st.columns(2)
    col1.metric("Total spent", f"₹{df['Amount'].sum():,.2f}")
    col2.metric("Number of expenses", len(df))

    st.subheader("All expenses")
    st.dataframe(df.drop(columns="id"), use_container_width=True)

    st.subheader("Spending by category")
    st.bar_chart(df.groupby("Category")["Amount"].sum())

    st.subheader("Delete an expense")
    labels = {
        row["id"]: f"{row['Date']} | {row['Name']} | ₹{row['Amount']}"
        for _, row in df.iterrows()
    }
    chosen = st.selectbox(
        "Choose an expense", list(labels.keys()), format_func=lambda i: labels[i]
    )
    if st.button("Delete"):
        delete_expense(user_id, chosen)
        st.rerun()


# ---------- App start ----------
init_db()

if "user_id" in st.session_state:
    tracker_page()
else:
    auth_page()