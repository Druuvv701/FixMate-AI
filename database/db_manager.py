import os

import sqlite3
from pathlib import Path
from contextlib import closing


class DatabaseManager:

    def __init__(self):

        project_root = Path(os.environ.get("FIXMATE_DATA_ROOT", str(Path(__file__).resolve().parents[1])))

        self.data_dir = project_root / "data"
        self.data_dir.mkdir(exist_ok=True)

        self.db_path = self.data_dir / "fixmate.db"

        self.initialize_database()

    def connect(self):

        return sqlite3.connect(
            self.db_path,
            timeout=10
        )

    def initialize_database(self):

        with closing(self.connect()) as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS system_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL UNIQUE,
                    cpu_usage REAL,
                    cpu_frequency REAL,
                    ram_usage REAL,
                    ram_available_gb REAL,
                    disk_usage REAL,
                    disk_free_gb REAL,
                    battery_percentage REAL,
                    power_plugged INTEGER,
                    network_sent_mb REAL,
                    network_received_mb REAL,
                    process_count INTEGER
                )
            """)

            conn.commit()

    def insert_metrics(self, data):

        plugged = data.get("power_plugged")

        if isinstance(plugged, str):
            plugged = {
                "true": 1,
                "false": 0
            }.get(plugged.lower())

        elif plugged is not None:
            plugged = int(plugged)

        def number(key):
            value = data.get(key)
            return float(value) if value not in (None, "") else None

        with closing(self.connect()) as conn:

            cursor = conn.execute("""
                INSERT OR IGNORE INTO system_metrics (
                    timestamp,
                    cpu_usage,
                    cpu_frequency,
                    ram_usage,
                    ram_available_gb,
                    disk_usage,
                    disk_free_gb,
                    battery_percentage,
                    power_plugged,
                    network_sent_mb,
                    network_received_mb,
                    process_count
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data["timestamp"],
                number("cpu_usage"),
                number("cpu_frequency"),
                number("ram_usage"),
                number("ram_available_gb"),
                number("disk_usage"),
                number("disk_free_gb"),
                number("battery_percentage"),
                plugged,
                number("network_sent_mb"),
                number("network_received_mb"),
                number("process_count")
            ))

            conn.commit()

            return cursor.rowcount == 1

    def get_recent_metrics(self, limit=10):

        with closing(self.connect()) as conn:

            conn.row_factory = sqlite3.Row

            cursor = conn.execute("""
                SELECT *
                FROM system_metrics
                ORDER BY timestamp DESC
                LIMIT ?
            """, (limit,))

            return [dict(row) for row in cursor.fetchall()]

    def get_record_count(self):

        with closing(self.connect()) as conn:

            cursor = conn.execute("""
                SELECT COUNT(*) FROM system_metrics
            """)

            return cursor.fetchone()[0]


if __name__ == "__main__":

    db = DatabaseManager()

    print("FixMate AI database initialized!")
    print(f"Database location: {db.db_path}")
    print(f"Total records: {db.get_record_count()}")
