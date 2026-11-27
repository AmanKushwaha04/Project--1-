import streamlit as st
import pandas as pd
import plotly.express as px

from connect_db import get_banks

st.set_page_config(
    page_title="TrustLine Analytics",
    page_icon="🏦",
    layout="wide"
)

st.title("🏦 TrustLine Banking Analytics")
st.caption("Transaction Monitoring & Financial Insights")

@st.cache_data(ttl=10)
def load_transactions():
    banks = get_banks()
    records = []

    for _, bank in banks.iterrows():
        transactions = bank["transactions"]

        if isinstance(transactions, str):
            import json
            transactions = json.loads(transactions)

        for txn in transactions or []:
            records.append({
                "Bank": bank["name"],
                "User ID": bank["user_id"],
                "Type": txn.get("type"),
                "Amount": float(txn.get("amount", 0)),
                "Party": txn.get("party"),
                "Date": txn.get("createdAt")
            })

    df = pd.DataFrame(records)

    if not df.empty:
        df["Date"] = pd.to_datetime(df["Date"], utc=True)
        df["Transaction Date"] = df["Date"].dt.date
        df["Abs Amount"] = df["Amount"].abs()

    return df

try:
    df = load_transactions()

    if df.empty:
        st.warning("No transaction data available.")
        st.stop()

    deposits = df[df["Type"] == "deposit"]
    withdrawals = df[df["Type"] == "withdraw"]
    transfers = df[df["Type"].isin(["transfer_in", "transfer_out"])]

    total_deposits = deposits["Amount"].sum()
    total_withdrawals = abs(withdrawals["Amount"].sum())
    total_transfers = transfers["Abs Amount"].sum() / 2
    avg_transaction = df["Abs Amount"].mean()

    st.subheader("Financial Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Deposits", f"₹{total_deposits:,.2f}")
    c2.metric("Withdrawals", f"₹{total_withdrawals:,.2f}")
    c3.metric("Transfers", f"₹{total_transfers:,.2f}")
    c4.metric("Average Transaction", f"₹{avg_transaction:,.2f}")

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Transaction Type Distribution")
        type_counts = df["Type"].value_counts().reset_index()
        type_counts.columns = ["Type", "Count"]

        fig = px.pie(
            type_counts,
            names="Type",
            values="Count",
            hole=0.45
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Bank-wise Transaction Volume")

        bank_data = (
            df.groupby("Bank")["Abs Amount"]
            .sum()
            .reset_index()
        )

        fig = px.bar(
            bank_data,
            x="Bank",
            y="Abs Amount",
            labels={"Abs Amount": "Transaction Volume (₹)"}
        )
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Daily Transaction Trend")

    daily = (
        df.groupby("Transaction Date")
        .size()
        .reset_index(name="Transactions")
    )

    fig = px.line(
        daily,
        x="Transaction Date",
        y="Transactions",
        markers=True
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Transaction History")

    display_df = df[
        ["Bank", "Type", "Amount", "Party", "Date"]
    ].sort_values("Date", ascending=False)

    st.dataframe(display_df, use_container_width=True)

    st.caption(f"Total records analysed: {len(df)}")

except Exception as e:
    st.error(f"Unable to load analytics: {e}")
    st.info("Check that MySQL is running and your database configuration is correct.")
