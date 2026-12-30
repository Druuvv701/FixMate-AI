from collectors.process_monitor import ProcessMonitor
from collectors.storage_analyzer import StorageAnalyzer
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from assistant.ai_assistant import FixMateAssistant
from assistant.ai_assistant import FixMateAssistant
from pydantic import BaseModel, Field
from ml.anomaly_detector import AnomalyDetector
from collectors.battery_health import BatteryHealthMonitor
from collectors.event_log_reader import EventLogReader
from fastapi import HTTPException
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from collectors.system_monitor import SystemMonitor
from diagnostics.rule_engine import RuleEngine
from diagnostics.health_score import HealthScore
from database.db_manager import DatabaseManager

app = FastAPI(
    title="FixMate AI",
    version="1.0.0",
    description="Intelligent System Diagnostics Platform"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"]
)

monitor = SystemMonitor()
engine = RuleEngine()
scorer = HealthScore()
db = DatabaseManager()


@app.get("/")
def home():
    return {
        "application": "FixMate AI",
        "status": "Running"
    }


@app.get("/api/system")
def system():
    return monitor.get_system_info()


@app.get("/api/metrics")
def metrics():
    return monitor.get_all_metrics()


@app.get("/api/diagnostics")
def diagnostics():
    data = monitor.get_all_metrics()
    results = engine.analyze(data)
    score = scorer.calculate(results)

    return {
        "health_score": score,
        "status": scorer.get_status(score),
        "results": results
    }


@app.get("/api/battery")
def battery():
    return monitor.get_battery_info()


@app.get("/api/storage")
def storage():
    return monitor.get_disk_info()


@app.get("/api/history")
def history():
    return {
        "total_records": db.get_record_count(),
        "records": db.get_recent_metrics(50)
    }


@app.get("/api/dashboard")
def dashboard():
    data = monitor.get_all_metrics()
    results = engine.analyze(data)
    score = scorer.calculate(results)

    return {
        "metrics": data,
        "health_score": score,
        "status": scorer.get_status(score),
        "diagnostics": results,
        "total_records": db.get_record_count()
    }
@app.get("/api/event-logs")
def get_event_logs():

    try:
        reader = EventLogReader()
        return reader.get_summary()

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Windows event logs are currently unavailable."
        )
@app.get("/api/battery-health")
def battery_health():

    try:
        monitor = BatteryHealthMonitor()
        return monitor.get_battery_health()

    except Exception:
        app_logger = __import__("logging").getLogger("uvicorn.error")
        app_logger.exception("Battery health collection failed")

        raise HTTPException(
            status_code=503,
            detail="Battery health information unavailable."
        )
@app.get("/api/anomaly")
def detect_anomaly():

    try:
        detector = AnomalyDetector()
        return detector.detect()

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Anomaly detection is unavailable."
        )
    class AssistantRequest(BaseModel):

        question: str = Field(
        min_length=1,
        max_length=2000
    )


class AssistantRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000
    )


@app.post("/api/assistant")
def ask_assistant(request: AssistantRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=422,
            detail="Question cannot be empty."
        )

    try:
        assistant = FixMateAssistant()
        return assistant.ask(request.question)

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="FixMate Assistant is unavailable."
        )
@app.get("/api/storage-analysis")
def storage_analysis():

    try:

        analyzer = StorageAnalyzer()

        return analyzer.analyze()

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Storage analysis failed."
        )
@app.get("/api/processes")
def get_processes():

    try:

        monitor = ProcessMonitor()

        return monitor.get_processes()

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Process monitoring unavailable."
        )