from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

BASE = Path(__file__).parent
df = pd.read_csv(BASE / "data" / "transactions.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])

output = BASE / "reports"
output.mkdir(exist_ok=True)

# 1. Transaction amount distribution
plt.figure(figsize=(9, 5))
plt.hist(df["amount"], bins=50)
plt.title("Transaction Amount Distribution")
plt.xlabel("Transaction Amount (INR)")
plt.ylabel("Frequency")
plt.tight_layout()
plt.savefig(output / "amount_distribution.png")
plt.close()

# 2. Transaction type distribution
plt.figure(figsize=(8, 5))
df["transaction_type"].value_counts().plot(kind="bar")
plt.title("Transaction Type Distribution")
plt.xlabel("Transaction Type")
plt.ylabel("Number of Transactions")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(output / "transaction_types.png")
plt.close()

# 3. Monthly transaction volume
monthly = df.set_index("timestamp").resample("ME")["amount"].sum()

plt.figure(figsize=(10, 5))
plt.plot(monthly.index, monthly.values, marker="o")
plt.title("Monthly Transaction Volume")
plt.xlabel("Month")
plt.ylabel("Transaction Volume (INR)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(output / "monthly_volume.png")
plt.close()

# 4. Normal vs anomaly comparison
plt.figure(figsize=(8, 5))
df.boxplot(column="amount", by="is_anomaly")
plt.title("Normal vs Anomalous Transaction Amounts")
plt.suptitle("")
plt.xlabel("Anomaly Label (0 = Normal, 1 = Anomaly)")
plt.ylabel("Amount (INR)")
plt.tight_layout()
plt.savefig(output / "anomaly_comparison.png")
plt.close()

print("EDA visualizations generated successfully!")
for file in sorted(output.glob("*.png")):
    print(file.name)
