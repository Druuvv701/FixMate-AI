import os

import csv
from pathlib import Path

from database.db_manager import DatabaseManager


def import_telemetry():

    db = DatabaseManager()

    project_root = Path(os.environ.get("FIXMATE_DATA_ROOT", str(Path(__file__).resolve().parents[1])))

    csv_path = project_root / "data" / "system_telemetry.csv"

    if not csv_path.exists():

        print("Telemetry CSV file not found.")
        return

    imported = 0
    skipped = 0

    with open(csv_path, "r", encoding="utf-8", newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:

            if db.insert_metrics(row):
                imported += 1
            else:
                skipped += 1

    print("=" * 50)
    print("FIXMATE AI - DATA IMPORT")
    print("=" * 50)

    print(f"New records imported: {imported}")
    print(f"Duplicate records skipped: {skipped}")
    print(f"Total database records: {db.get_record_count()}")

    print("Import completed successfully!")


if __name__ == "__main__":

    import_telemetry()
