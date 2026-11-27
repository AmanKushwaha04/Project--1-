from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    classification_report,
    confusion_matrix,
    accuracy_score
)

BASE = Path(__file__).parent
DATA_PATH = BASE / "data" / "transactions.csv"
REPORT_PATH = BASE / "reports"
REPORT_PATH.mkdir(exist_ok=True)

# 1. Load dataset
df = pd.read_csv(DATA_PATH)
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Keep actual labels only for evaluation
actual_labels = df["is_anomaly"].copy()

# 2. Feature engineering
features = pd.DataFrame()

features["log_amount"] = np.log1p(df["amount"])

features["hour"] = df["timestamp"].dt.hour
features["day_of_week"] = df["timestamp"].dt.dayofweek

# Encode categorical features
categorical_columns = [
    "transaction_type",
    "merchant_category",
    "city",
    "channel"
]

encoded = pd.get_dummies(
    df[categorical_columns],
    dtype=int
)

X = pd.concat([features, encoded], axis=1)

# Scale numerical features only
numeric_columns = ["log_amount", "hour", "day_of_week"]

scaler = StandardScaler()
X[numeric_columns] = scaler.fit_transform(X[numeric_columns])

# 3. Train Isolation Forest
model = IsolationForest(
    n_estimators=200,
    contamination=0.02,
    random_state=42
)

predictions = model.fit_predict(X)

# Isolation Forest: -1 = anomaly, 1 = normal
predicted_labels = (predictions == -1).astype(int)

# 4. Evaluate model against synthetic labels
print("\n========== ISOLATION FOREST RESULTS ==========")

print("Total transactions:", len(df))
print("Actual anomalies:", int(actual_labels.sum()))
print("Predicted anomalies:", int(predicted_labels.sum()))

print("\nAccuracy:")
print(round(accuracy_score(actual_labels, predicted_labels), 4))

print("\nConfusion Matrix:")
print(confusion_matrix(actual_labels, predicted_labels))

print("\nClassification Report:")
print(classification_report(
    actual_labels,
    predicted_labels,
    target_names=["Normal", "Anomaly"],
    zero_division=0
))

# 5. Save predictions
results = df.copy()
results["predicted_anomaly"] = predicted_labels
results["anomaly_score"] = -model.score_samples(X)

output_path = REPORT_PATH / "fraud_detection_results.csv"
results.to_csv(output_path, index=False)

# 6. Save model and preprocessing information
joblib.dump(
    {
        "model": model,
        "scaler": scaler,
        "feature_columns": X.columns.tolist(),
        "numeric_columns": numeric_columns
    },
    BASE / "isolation_forest_model.joblib"
)

print("\n========== SAVED FILES ==========")
print("Predictions:", output_path)
print("Model:", BASE / "isolation_forest_model.joblib")

print("\n========== TOP SUSPICIOUS TRANSACTIONS ==========")
print(
    results.sort_values("anomaly_score", ascending=False)[
        ["transaction_id", "transaction_type", "amount",
         "city", "channel", "predicted_anomaly", "anomaly_score"]
    ].head(10).to_string(index=False)
)

print("\nML training and evaluation completed!")
