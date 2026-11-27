from pathlib import Path
import numpy as np
import pandas as pd

# Reproducible synthetic dataset
rng = np.random.default_rng(42)

TOTAL = 5000
ANOMALIES = 100

transaction_types = ["deposit", "withdrawal", "transfer", "payment"]
type_probabilities = [0.20, 0.25, 0.25, 0.30]

categories = [
    "shopping", "food", "travel", "bills",
    "entertainment", "healthcare", "education"
]

cities = [
    "Delhi", "Mumbai", "Pune", "Bengaluru",
    "Hyderabad", "Chennai", "Kolkata"
]

channels = ["UPI", "ATM", "Web", "Mobile"]

# Generate normal transactions
types = rng.choice(
    transaction_types,
    TOTAL - ANOMALIES,
    p=type_probabilities
)

amounts = []

for transaction_type in types:
    if transaction_type == "deposit":
        amount = rng.lognormal(mean=7.5, sigma=0.65)
    elif transaction_type == "withdrawal":
        amount = rng.lognormal(mean=6.5, sigma=0.65)
    elif transaction_type == "transfer":
        amount = rng.lognormal(mean=7.0, sigma=0.85)
    else:
        amount = rng.lognormal(mean=6.0, sigma=0.60)

    amounts.append(round(float(np.clip(amount, 50, 50000)), 2))

normal = pd.DataFrame({
    "transaction_type": types,
    "amount": amounts,
    "merchant_category": rng.choice(categories, TOTAL - ANOMALIES),
    "city": rng.choice(cities, TOTAL - ANOMALIES),
    "channel": rng.choice(channels, TOTAL - ANOMALIES),
    "is_anomaly": 0
})

# Generate deliberately unusual transactions
anomaly_types = rng.choice(
    transaction_types,
    ANOMALIES
)

anomaly = pd.DataFrame({
    "transaction_type": anomaly_types,
    "amount": np.round(rng.uniform(75000, 250000, ANOMALIES), 2),
    "merchant_category": rng.choice(categories, ANOMALIES),
    "city": rng.choice(cities, ANOMALIES),
    "channel": rng.choice(channels, ANOMALIES),
    "is_anomaly": 1
})

# Combine and shuffle
df = pd.concat([normal, anomaly], ignore_index=True)

df.insert(
    0,
    "transaction_id",
    [f"TXN{i:06d}" for i in range(1, TOTAL + 1)]
)

df.insert(
    2,
    "account_id",
    rng.integers(10001, 11001, TOTAL)
)

start_date = pd.Timestamp("2026-01-01")
end_date = pd.Timestamp("2026-11-27")

random_seconds = rng.integers(
    0,
    int((end_date - start_date).total_seconds()),
    TOTAL
)

df.insert(
    3,
    "timestamp",
    start_date + pd.to_timedelta(random_seconds, unit="s")
)

df = df.sample(frac=1, random_state=42).reset_index(drop=True)

# Save CSV
output = Path(__file__).parent / "data" / "transactions.csv"
output.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(output, index=False)

print("\nDataset generated successfully!")
print(f"File: {output}")
print(f"Total transactions: {len(df)}")
print(f"Normal transactions: {(df['is_anomaly'] == 0).sum()}")
print(f"Unusual transactions: {(df['is_anomaly'] == 1).sum()}")
print("\nTransaction type distribution:")
print(df["transaction_type"].value_counts())
print("\nAnomaly distribution:")
print(df["is_anomaly"].value_counts())
print("\nFirst 5 records:")
print(df.head())
