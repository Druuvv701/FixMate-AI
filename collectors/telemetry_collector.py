import os
from database.db_manager import DatabaseManager
import csv
import time
from pathlib import Path

from collectors.system_monitor import SystemMonitor


class TelemetryCollector:

    def __init__(self, interval=5):

        self.monitor = SystemMonitor()
        self.db = DatabaseManager()
        self.interval = interval

        project_root = Path(os.environ.get("FIXMATE_DATA_ROOT", str(Path(__file__).resolve().parents[1])))

        self.data_dir = project_root / "data"
        self.data_dir.mkdir(exist_ok=True)

        self.file_path = self.data_dir / "system_telemetry.csv"

        self.columns = [
            "timestamp",
            "cpu_usage",
            "cpu_frequency",
            "ram_usage",
            "ram_available_gb",
            "disk_usage",
            "disk_free_gb",
            "battery_percentage",
            "power_plugged",
            "network_sent_mb",
            "network_received_mb",
            "process_count"
        ]

        self.initialize_csv()

    def initialize_csv(self):

        if not self.file_path.exists() or self.file_path.stat().st_size == 0:

            with open(
                self.file_path,
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.DictWriter(
                    file,
                    fieldnames=self.columns
                )

                writer.writeheader()

    def collect_data(self):

        metrics = self.monitor.get_all_metrics()

        return {
            "timestamp": metrics["timestamp"],

            "cpu_usage":
                metrics["cpu"]["usage_percent"],

            "cpu_frequency":
                metrics["cpu"]["frequency_mhz"],

            "ram_usage":
                metrics["memory"]["usage_percent"],

            "ram_available_gb":
                metrics["memory"]["available_gb"],

            "disk_usage":
                metrics["disk"]["usage_percent"],

            "disk_free_gb":
                metrics["disk"]["free_gb"],

            "battery_percentage":
                metrics["battery"].get("percentage"),

            "power_plugged":
                metrics["battery"].get("charging"),

            "network_sent_mb":
                metrics["network"]["sent_mb"],

            "network_received_mb":
                metrics["network"]["received_mb"],

            "process_count":
                metrics["processes"]["total_processes"]
        }

    def save_data(self, data):

        with open(
            self.file_path,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=self.columns
            )

            writer.writerow(data)

    def start(self):

        print("=" * 65)
        print("        FIXMATE AI - LIVE TELEMETRY COLLECTOR")
        print("=" * 65)

        print(f"Sampling interval: {self.interval} seconds")
        print(f"Dataset: {self.file_path}")
        print("Press Ctrl+C to stop monitoring.\n")

        count = 0

        try:

            while True:

                start_time = time.monotonic()

                data = self.collect_data()

                self.save_data(data)
                self.db.insert_metrics(data)

                count += 1

                print(
                    f"[{count}] "
                    f"CPU: {data['cpu_usage']}% | "
                    f"RAM: {data['ram_usage']}% | "
                    f"Disk: {data['disk_usage']}% | "
                    f"Battery: {data['battery_percentage']}% | "
                    f"Processes: {data['process_count']}"
                )

                elapsed = time.monotonic() - start_time

                time.sleep(
                    max(0, self.interval - elapsed)
                )

        except KeyboardInterrupt:

            print("\nMonitoring stopped safely.")
            print(f"Records collected: {count}")
            print(f"Dataset saved to: {self.file_path}")


if __name__ == "__main__":

    collector = TelemetryCollector(interval=5)

    collector.start()
