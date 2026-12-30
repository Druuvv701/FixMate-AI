
import pandas as pd
import numpy as np

from contextlib import closing

from database.db_manager import DatabaseManager


FEATURES = [
    "cpu_usage",
    "ram_usage",
    "process_count"
]


def load_dataset():

    db = DatabaseManager()

    with closing(db.connect()) as conn:

        df = pd.read_sql_query(
            """
            SELECT
                timestamp,
                cpu_usage,
                ram_usage,
                process_count
            FROM system_metrics
            ORDER BY timestamp ASC
            """,
            conn
        )

    return df


def preprocess_data(df):

    df = df.copy()

    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    for column in FEATURES:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df = df.replace(
        [np.inf, -np.inf],
        np.nan
    )

    df = df.dropna(
        subset=["timestamp"] + FEATURES
    )

    df = df[
        df["cpu_usage"].between(0, 100)
    ]

    df = df[
        df["ram_usage"].between(0, 100)
    ]

    df = df[
        df["process_count"] > 0
    ]

    df = df.drop_duplicates(
        subset=["timestamp"]
    )

    df = df.sort_values(
        "timestamp"
    ).reset_index(drop=True)

    return df


if __name__ == "__main__":

    raw_data = load_dataset()

    clean_data = preprocess_data(raw_data)

    print("=" * 55)
    print("FIXMATE AI - DATA PREPROCESSING")
    print("=" * 55)

    print("Original records:", len(raw_data))
    print("Clean records:", len(clean_data))
    print("Removed records:",
          len(raw_data) - len(clean_data))

    print("\nSelected ML features:", FEATURES)

    print("\nDataset preview:")

    print(clean_data.head())

    print("\nStatistical summary:")

    print(clean_data[FEATURES].describe())
