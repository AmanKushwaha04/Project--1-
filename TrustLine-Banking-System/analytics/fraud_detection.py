from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)

BASE = Path(__file__).parent
DATA_PATH = BASE / "data" / "transactions.csv"
REPORT_PATH = BASE / "reports"
REPORT_PATH.mkdir(exist_ok=True)

# 1. Load dataset
df = pd.read_csv(DATA_PATH)
df["timestamp"] = pd.to_datetime(df["timestamp"])

# Labels are reserved for evaluation and splitting only
y = df["is_anomaly"]

# 2. Feature engineering
X = pd.DataFrame({
    "log_amount": np.log1p(df["amount"]),
    "hour": df["timestamp"].dt.hour,
    "day_of_week": df["timestamp"].dt.day_of_week,
    "transaction_type": df["transaction_type"],
    "merchant_category": df["merchant_category"],
    "city": df["city"],
    "channel": df["channel"]
})

# 3. Train-test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

numeric_features = ["log_amount", "hour", "day_of_week"]

categorical_features = [
    "transaction_type",
    "merchant_category",
    "city",
    "channel"
]

preprocessor = ColumnTransformer([
    ("numeric", StandardScaler(), numeric_features),
    ("categorical", OneHotEncoder(handle_unknown="ignore"), categorical_features)
])

# 4. Build ML pipeline
model = Pipeline([
    ("preprocessor", preprocessor),
    ("isolation_forest", IsolationForest(
        n_estimators=200,
        contamination=0.02,
        random_state=42
    ))
])

# 5. Train only on training features
model.fit(X_train)

# 6. Predict unseen test data
predictions = model.predict(X_test)
predicted_labels = (predictions == -1).astype(int)

# 7. Evaluate
print("\n========== TRAIN-TEST INFORMATION ==========")
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Actual test anomalies:", int(y_test.sum()))
print("Predicted anomalies:", int(predicted_labels.sum()))

print("\n========== MODEL PERFORMANCE ==========")
print("Accuracy:", round(
    accuracy_score(y_test, predicted_labels), 4
))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, predicted_labels))

print("\nClassification Report:")
print(classification_report(
    y_test,
    predicted_labels,
    target_names=["Normal", "Anomaly"],
    zero_division=0
))

# 8. Save test predictions
results = df.loc[X_test.index].copy()
results["predicted_anomaly"] = predicted_labels
results["anomaly_score"] = -model.score_samples(X_test)

results.to_csv(
    REPORT_PATH / "fraud_detection_test_results.csv",
    index=False
)

# 9. Save trained pipeline
joblib.dump(
    model,
    BASE / "isolation_forest_model.joblib"
)

print("\n========== FILES SAVED ==========")
print("Model: analytics/isolation_forest_model.joblib")
print("Test results: analytics/reports/fraud_detection_test_results.csv")

print("\n========== TOP SUSPICIOUS TEST TRANSACTIONS ==========")
print(
    results.sort_values("anomaly_score", ascending=False)[
        ["transaction_id", "amount", "transaction_type",
         "city", "channel", "predicted_anomaly", "anomaly_score"]
    ].head(10).to_string(index=False)
)

print("\nValidation completed successfully!")
