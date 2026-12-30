import os

import joblib
import pandas as pd

from pathlib import Path
from datetime import datetime

from collectors.system_monitor import SystemMonitor


class AnomalyDetector:

    def __init__(self):

        project_root = Path(os.environ.get("FIXMATE_DATA_ROOT", str(Path(__file__).resolve().parents[1])))

        self.model_path = (
            project_root
            / "models"
            / "anomaly_model.joblib"
        )

        self.monitor = SystemMonitor()


    def detect(self):

        if not self.model_path.exists():

            return {
                "model_available": False,
                "status": "MODEL NOT TRAINED"
            }


        # LOAD OUR LOCALLY TRAINED MODEL

        artifact = joblib.load(self.model_path)

        model = artifact["model"]

        metadata = artifact["metadata"]

        features = metadata["features"]


        # COLLECT CURRENT SYSTEM READINGS

        metrics = self.monitor.get_all_metrics()

        current_data = {
            "cpu_usage":
                metrics["cpu"]["usage_percent"],

            "ram_usage":
                metrics["memory"]["usage_percent"],

            "process_count":
                metrics["processes"]["total_processes"]
        }


        X = pd.DataFrame(
            [current_data],
            columns=features
        )


        # LIVE PREDICTION

        prediction = int(
            model.predict(X)[0]
        )

        decision_score = float(
            model.decision_function(X)[0]
        )

        is_anomaly = prediction == -1


        if is_anomaly:

            status = "UNUSUAL BEHAVIOR"

            recommendation = (
                "Review current workloads and active "
                "processes. This pattern differs from "
                "historical training data."
            )

        else:

            status = "TYPICAL BEHAVIOR"

            recommendation = (
                "Current readings are within the patterns "
                "learned by the model."
            )


        return {
            "model_available": True,
            "algorithm": "Isolation Forest",
            "is_anomaly": is_anomaly,
            "status": status,
            "decision_score": round(decision_score, 6),
            "current_metrics": current_data,
            "recommendation": recommendation,
            "model_metadata": metadata,
            "timestamp": datetime.now().isoformat()
        }


if __name__ == "__main__":

    import json

    detector = AnomalyDetector()

    result = detector.detect()

    print("=" * 60)

    print("FIXMATE AI - LIVE ANOMALY DETECTION")

    print("=" * 60)

    print(json.dumps(result, indent=4))
