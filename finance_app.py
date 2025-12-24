import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import date

# --- Configuration ---
DATA_FILE = "finance_data.csv"

# --- Data Handling Functions ---
def load_data():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE)
    else:
        # Create empty dataframe with columns if file doesn't exist
        return pd.DataFrame(columns=["Date", "Type", "Category", "Amount", "Description"])

def save_data(date_input, type_input, category_input, amount_input, desc_input):
    new_data = pd.DataFrame({
        "Date": [date_input],
        "Type": [type_input],
        "Category": [category_input],
        "Amount": [amount_input],
        "Description": [desc_input]
    })
    
    if os.path.exists(DATA_FILE):
        new_data.to_csv(DATA_FILE, mode='a', header=False, index=False)
    else:
        new_data.to_csv(DATA_FILE, mode='w', header=True, index=False)

# --- Page Setup ---
st.set_page_config(page_title="Personal Finance Tracker", layout="wide")
st.title("💰 Personal Financial Control")

# --- Sidebar: Add Transaction ---
st.sidebar.header("Add New Transaction")
with st.sidebar.form("entry_form", clear_on_submit=True):
    date_entry = st.date_input("Date", date.today())
    trans_type = st.selectbox("Type", ["Income", "Expense"])
    
    # Dynamic categories based on type
    if trans_type == "Income":
        category_options = ["Salary", "Freelance", "Investment", "Other"]
    else:
        category_options = ["Rent", "Food", "Transport", "Utilities", "Entertainment", "Shopping", "Health", "Other"]
        
    category = st.selectbox("Category", category_options)
    amount = st.number_input("Amount", min_value=0.0, format="%.2f")
    description = st.text_input("Description (Optional)")
    
    submitted = st.form_submit_button("Save Transaction")
    if submitted and amount > 0:
        save_data(date_entry, trans_type, category, amount, description)
        st.sidebar.success("Transaction Saved!")
    elif submitted and amount == 0:
        st.sidebar.error("Amount must be greater than 0.")

# --- Main Dashboard ---
df = load_data()

if not df.empty:
    # Ensure Date column is datetime
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values(by="Date", ascending=False)

    # Calculate Totals
    total_income = df[df["Type"] == "Income"]["Amount"].sum()
    total_expense = df[df["Type"] == "Expense"]["Amount"].sum()
    balance = total_income - total_expense

    # Display KPI Metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Income", f"${total_income:,.2f}", delta_color="normal")
    col2.metric("Total Expense", f"${total_expense:,.2f}", delta_color="inverse")
    col3.metric("Net Balance", f"${balance:,.2f}", delta_color="off")

    st.markdown("---")

    # --- Graphs & Charts ---
    c1, c2 = st.columns(2)

    with c1:
        st.subheader("Expenses by Category")
        expense_df = df[df["Type"] == "Expense"]
        if not expense_df.empty:
            fig_pie = px.pie(expense_df, values="Amount", names="Category", hole=0.4)
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No expenses recorded yet.")

    with c2:
        st.subheader("Income vs Expense Trend")
        # Group by Date and Type
        daily_df = df.groupby(["Date", "Type"])["Amount"].sum().reset_index()
        fig_line = px.bar(daily_df, x="Date", y="Amount", color="Type", barmode="group",
                          color_discrete_map={"Income": "green", "Expense": "red"})
        st.plotly_chart(fig_line, use_container_width=True)

    # --- Recent Transactions Table ---
    st.subheader("Recent Transactions")
    st.dataframe(df, use_container_width=True)

else:
    st.info("No data found. Add a transaction from the sidebar to get started!")