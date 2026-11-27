from pathlib import Path
import pandas as pd
import numpy as np

DATA = Path(__file__).parent / "data" / "transactions.csv"

df = pd.read_csv(DATA)
df["timestamp"] = pd.to_datetime(df["timestamp"])

print("\n========== DATASET OVERVIEW ==========")
print("Shape:", df.shape)
print("\nColumns:")
print(df.columns.tolist())

print("\n========== DATA QUALITY ==========")
print("Missing values:\n", df.isnull().sum())
print("\nDuplicate rows:", df.duplicated().sum())
print("Duplicate transaction IDs:", df["transaction_id"].duplicated().sum())

print("\n========== DESCRIPTIVE STATISTICS ==========")
print(df["amount"].describe())

print("\nMean:", round(df["amount"].mean(), 2))
print("Median:", round(df["amount"].median(), 2))
print("Standard Deviation:", round(df["amount"].std(), 2))
print("Variance:", round(df["amount"].var(), 2))
print("75th Percentile:", round(df["amount"].quantile(0.75), 2))
print("95th Percentile:", round(df["amount"].quantile(0.95), 2))

print("\n========== TRANSACTION TYPE ANALYSIS ==========")
print(df["transaction_type"].value_counts())

print("\nAverage amount by transaction type:")
print(df.groupby("transaction_type")["amount"].mean().round(2))

print("\n========== CITY-WISE ANALYSIS ==========")
print(df.groupby("city").agg(
    total_transactions=("transaction_id", "count"),
    total_volume=("amount", "sum"),
    average_amount=("amount", "mean")
).round(2).sort_values("total_volume", ascending=False))

print("\n========== CHANNEL-WISE ANALYSIS ==========")
print(df["channel"].value_counts())

print("\n========== ANOMALY ANALYSIS ==========")
print(df["is_anomaly"].value_counts())

print("\nAverage transaction amount by anomaly label:")
print(df.groupby("is_anomaly")["amount"].agg(
    ["count", "mean", "median", "min", "max"]
).round(2))

print("\n========== MONTHLY ANALYSIS ==========")
df["month"] = df["timestamp"].dt.to_period("M")
print(df.groupby("month")["amount"].agg(
    ["count", "sum", "mean"]
).round(2))

print("\n========== EDA COMPLETED ==========")
