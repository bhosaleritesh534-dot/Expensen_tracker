import os
from datetime import date

import pandas as pd
import streamlit as st

FILE = "expenses.csv"
COLUMNS = ["Date", "Name", "Category", "Amount"]
CATEGORIES = ["Food", "Travel", "Bills", "Shopping", "Health", "Other"]

st.set_page_config(page_title="Expense Tracker", page_icon="💰")
st.title("💰 Expense Tracker")


def load_data():
    if os.path.exists(FILE):
        return pd.read_csv(FILE)
    return pd.DataFrame(columns=COLUMNS)


def save_data(df):
    df.to_csv(FILE, index=False)


df = load_data()

# ---------- Add expense (sidebar) ----------
with st.sidebar:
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
            new_row = pd.DataFrame(
                [[d, name.strip(), category, amount]], columns=COLUMNS
            )
            df = pd.concat([df, new_row], ignore_index=True)
            save_data(df)
            st.success("Expense added!")

# ---------- Show data ----------
if df.empty:
    st.info("No expenses yet. Add one from the sidebar.")
else:
    col1, col2 = st.columns(2)
    col1.metric("Total spent", f"₹{df['Amount'].sum():,.2f}")
    col2.metric("Number of expenses", len(df))

    st.subheader("All expenses")
    st.dataframe(df, use_container_width=True)

    st.subheader("Spending by category")
    st.bar_chart(df.groupby("Category")["Amount"].sum())

    st.subheader("Delete an expense")
    row = st.selectbox(
        "Choose an expense",
        df.index,
        format_func=lambda i: f"{df.loc[i, 'Date']} | {df.loc[i, 'Name']} | ₹{df.loc[i, 'Amount']}",
    )
    if st.button("Delete"):
        df = df.drop(row).reset_index(drop=True)
        save_data(df)
        st.rerun()