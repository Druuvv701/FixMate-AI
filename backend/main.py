from collectors.process_monitor import ProcessMonitor
from collectors.storage_analyzer import StorageAnalyzer
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from assistant.ai_assistant import FixMateAssistant
from ml.anomaly_detector import AnomalyDetector
from collectors.battery_health import BatteryHealthMonitor
from collectors.event_log_reader import EventLogReader
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import os

from collectors.system_monitor import SystemMonitor
from diagnostics.rule_engine import RuleEngine
from diagnostics.health_score import HealthScore
from database.db_manager import DatabaseManager

app = FastAPI(
    title="FixMate AI",
    version="1.0.0",
    description="Intelligent System Diagnostics Platform"
)

app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=[] if os.environ.get("FIXMATE_UI_ROOT") else [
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


@app.get("/api/health")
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

# Serve the built React app on the same loopback origin as the backend.
# Development still uses the Vite proxy and does not require a dist folder.
ui_root = Path(os.environ.get("FIXMATE_UI_ROOT", str(Path(__file__).resolve().parents[1] / "frontend" / "dist")))

@app.middleware("http")
async def local_api_guard(request, call_next):
    if request.url.path.startswith("/api/"):
        # Block browser requests from unrelated websites. Vite development is
        # proxied through the same local host; command-line requests have no Origin.
        origin = request.headers.get("origin")
        allowed = {f"http://{request.headers.get('host')}"}
        if not os.environ.get("FIXMATE_UI_ROOT"):
            allowed.update({"http://localhost:5173", "http://127.0.0.1:5173"})
        if origin and origin not in allowed:
            return JSONResponse({"detail": "Local requests only"}, status_code=403)
        if request.headers.get("sec-fetch-site") == "cross-site":
            return JSONResponse({"detail": "Local requests only"}, status_code=403)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response
    return await call_next(request)

if (ui_root / "index.html").is_file():
    app.mount("/assets", StaticFiles(directory=ui_root / "assets"), name="assets")
    for route in ("/favicon.png", "/favicon.svg", "/icons.svg"):
        # Avoid exposing a query parameter that can change the file path.
        def make_handler(path):
            def handler():
                return FileResponse(ui_root / path.lstrip("/"))
            return handler
        app.add_api_route(route, make_handler(route), include_in_schema=False)

@app.get("/{route:path}", include_in_schema=False)
def frontend_page(route: str):
    if route == "api" or route.startswith("api/"):
        raise HTTPException(status_code=404, detail="API route not found")
    if (ui_root / "index.html").is_file():
        return FileResponse(ui_root / "index.html")
    if not route:
        return home()
    raise HTTPException(status_code=404, detail="Frontend not built")
