import json
import pandas as pd
from connect_db import get_banks

# Fetch bank records from MySQL
banks_df = get_banks()

# Convert JSON transactions into individual rows
all_transactions = []

for _, bank in banks_df.iterrows():

    transactions = bank["transactions"]

    if isinstance(transactions, str):
        transactions = json.loads(transactions)

    if not transactions:
        continue

    for transaction in transactions:
        all_transactions.append({
            "bank_name": bank["name"],
            "user_id": bank["user_id"],
            "type": transaction.get("type"),
            "amount": transaction.get("amount"),
            "party": transaction.get("party"),
            "direction": transaction.get("direction"),
            "createdAt": transaction.get("createdAt")
        })

# Create DataFrame
df = pd.DataFrame(all_transactions)

if not df.empty:
    df["createdAt"] = pd.to_datetime(df["createdAt"], utc=True)
    df["amount"] = pd.to_numeric(df["amount"])

print("\n===== TRUSTLINE TRANSACTION DATA =====")
print(df.to_string(index=False))

print("\n===== BASIC STATISTICS =====")
print("Total transactions:", len(df))
print("Total credit:", df.loc[df["direction"] == "credit", "amount"].sum())
print("Total debit:", abs(df.loc[df["direction"] == "debit", "amount"].sum()))
print("Average transaction:", df["amount"].abs().mean())
