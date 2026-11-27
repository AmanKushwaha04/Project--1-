import pandas as pd
from transaction_analysis import df

print("\n========== TRUSTLINE ADVANCED ANALYTICS ==========")

# Separate transaction categories
deposits = df[df["type"] == "deposit"]
withdrawals = df[df["type"] == "withdraw"]
transfers = df[df["type"].isin(["transfer_in", "transfer_out"])]

# KPI calculations
total_deposits = deposits["amount"].sum()
total_withdrawals = abs(withdrawals["amount"].sum())
total_transfers = transfers["amount"].abs().sum() / 2
average_transaction = df["amount"].abs().mean()
highest_transaction = df["amount"].abs().max()

print("\n--- FINANCIAL SUMMARY ---")
print("Total deposits:", total_deposits)
print("Total withdrawals:", total_withdrawals)
print("Total transferred (unique):", total_transfers)
print("Average transaction:", round(average_transaction, 2))
print("Highest transaction:", highest_transaction)

# Transaction type analysis
print("\n--- TRANSACTION TYPE SUMMARY ---")
print(
    df.groupby("type")["amount"]
    .agg(["count", "sum"])
)

# Bank-wise analysis
print("\n--- BANK-WISE SUMMARY ---")
print(
    df.groupby("bank_name")
    .agg(
        total_transactions=("amount", "count"),
        transaction_volume=("amount", lambda x: x.abs().sum()),
        average_amount=("amount", lambda x: x.abs().mean())
    )
)

# Daily transaction trend
print("\n--- DAILY TRANSACTION TREND ---")
df["date"] = df["createdAt"].dt.date
print(df.groupby("date")["amount"].count())

print("\n========== ANALYSIS COMPLETED ==========")
