import sys
import json
import joblib
import numpy as np
import pandas as pd

from pathlib import Path

BASE = Path(__file__).parent
MODEL_PATH = BASE / "isolation_forest_model.joblib"

TYPE_MAPPING = {
    "deposit": "deposit",
    "withdraw": "withdrawal",
    "withdrawal": "withdrawal",
    "transfer_in": "transfer",
    "transfer_out": "transfer",
    "transfer": "transfer",
    "qr_pay": "payment",
    "payment": "payment"
}

def predict_transactions(transactions):
    model = joblib.load(MODEL_PATH)

    records = []

    for txn in transactions:
        amount = abs(float(txn.get("amount") or 0))

        timestamp = pd.to_datetime(
            txn.get("createdAt"),
            errors="coerce"
        )

        if pd.isna(timestamp):
            timestamp = pd.Timestamp.now()

        raw_type = str(txn.get("type", "unknown")).lower()
        transaction_type = TYPE_MAPPING.get(raw_type, "unknown")

        records.append({
            "log_amount": np.log1p(amount),
            "hour": timestamp.hour,
            "day_of_week": timestamp.day_of_week,
            "transaction_type": transaction_type,
            "merchant_category": "unknown",
            "city": "unknown",
            "channel": "unknown"
        })

    if not records:
        return []

    features = pd.DataFrame(records)

    predictions = model.predict(features)
    scores = -model.score_samples(features)

    results = []

    for txn, prediction, score in zip(
        transactions, predictions, scores
    ):
        results.append({
            "bankName": txn.get("bankName", "Unknown"),
            "type": txn.get("type", "unknown"),
            "amount": abs(float(txn.get("amount") or 0)),
            "createdAt": txn.get("createdAt"),
            "anomalyScore": round(float(score), 6),
            "isAnomaly": bool(prediction == -1),
            "classification": (
                "Experimental Anomaly Flag"
                if prediction == -1 else "No Anomaly Flag"
            )
        })

    return results


if __name__ == "__main__":
    try:
        transactions = json.load(sys.stdin)

        if not isinstance(transactions, list):
            raise ValueError("Expected a JSON array of transactions")

        if len(transactions) > 10000:
            raise ValueError("Too many transactions")

        results = predict_transactions(transactions)

        print(json.dumps({
            "success": True,
            "totalTransactions": len(results),
            "flaggedTransactions": sum(
                item["isAnomaly"] for item in results
            ),
            "results": results
        }))

    except Exception as error:
        print(str(error), file=sys.stderr)
        sys.exit(1)
