import os

import json
import joblib

from datetime import datetime
from pathlib import Path

from sklearn.ensemble import IsolationForest

from ml.preprocessing import (
    load_dataset,
    preprocess_data,
    FEATURES
)


MINIMUM_RECORDS = 300


def train_model():

    print("=" * 60)
    print("FIXMATE AI - ISOLATION FOREST TRAINING")
    print("=" * 60)

    df = preprocess_data(load_dataset())

    print(f"Usable dataset records: {len(df)}")

    if len(df) < MINIMUM_RECORDS:

        print(
            f"At least {MINIMUM_RECORDS} usable "
            "records are required for experimental training."
        )

        print("Continue collecting telemetry.")

        return


    # CHRONOLOGICAL TRAIN AND TEST SPLIT

    split_index = int(len(df) * 0.8)

    train_data = df.iloc[:split_index]

    test_data = df.iloc[split_index:]

    X_train = train_data[FEATURES]

    X_test = test_data[FEATURES]


    if len(X_train.drop_duplicates()) < 20:

        print("Insufficient variation in training data.")

        print("Collect data across different workloads.")

        return


    print(f"Training records: {len(X_train)}")

    print(f"Testing records: {len(X_test)}")


    # TRAIN ISOLATION FOREST

    model = IsolationForest(
        n_estimators=200,
        contamination=0.05,
        random_state=42,
        n_jobs=1
    )

    print("\nTraining Isolation Forest...")

    model.fit(X_train)


    # EVALUATE HELD-OUT DATA

    predictions = model.predict(X_test)

    anomaly_count = int(
        (predictions == -1).sum()
    )

    normal_count = int(
        (predictions == 1).sum()
    )

    anomaly_rate = (
        anomaly_count / len(X_test)
    ) * 100


    # COMPARE WITH BASIC THRESHOLD RULES

    rule_flags = (
        (X_test["cpu_usage"] >= 80)
        | (X_test["ram_usage"] >= 80)
    )

    rule_anomaly_count = int(
        rule_flags.sum()
    )


    # SAVE MODEL AND METADATA

    metadata = {
        "algorithm": "Isolation Forest",
        "features": FEATURES,
        "training_records": len(X_train),
        "testing_records": len(X_test),
        "total_records": len(df),
        "normal_predictions": normal_count,
        "anomaly_predictions": anomaly_count,
        "test_anomaly_rate": round(anomaly_rate, 2),
        "rule_flagged_records": rule_anomaly_count,
        "contamination": 0.05,
        "trained_at": datetime.now().isoformat(),
        "evaluation_type": "Unlabeled chronological holdout"
    }

    project_root = Path(os.environ.get("FIXMATE_DATA_ROOT", str(Path(__file__).resolve().parents[1])))

    model_dir = project_root / "models"

    model_dir.mkdir(exist_ok=True)

    model_path = model_dir / "anomaly_model.joblib"

    temporary_path = model_dir / "anomaly_model.tmp"

    joblib.dump(
        {
            "model": model,
            "metadata": metadata
        },
        temporary_path
    )

    temporary_path.replace(model_path)

    with open(
        model_dir / "model_metadata.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(metadata, file, indent=4)


    print("\nMODEL EVALUATION")

    print("=" * 60)

    print(json.dumps(metadata, indent=4))

    print("=" * 60)

    print("Model saved successfully.")

    print(f"Model location: {model_path}")

    print(
        "Accuracy cannot be calculated "
        "without verified ground-truth labels."
    )


if __name__ == "__main__":

    train_model()
