"""Windows release launcher: browser UI, local-only API and local telemetry."""
import argparse
import logging
import os
from pathlib import Path
import socket
import sys
import threading
import time
import webbrowser

def run():
    parser = argparse.ArgumentParser(description="FixMate AI local diagnostics")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--port", type=int, default=0, help="Default: automatic free local port")
    args = parser.parse_args()
    root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    if sys.platform == "win32":
        default_data = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "FixMateAI"
    else:
        default_data = Path.home() / ".fixmate-ai"
    data_root = Path(os.environ.get("FIXMATE_DATA_ROOT", str(default_data)))
    data_root.mkdir(parents=True, exist_ok=True)
    os.environ["FIXMATE_DATA_ROOT"] = str(data_root)
    ui_root = root / "frontend" / "dist"
    if not (ui_root / "index.html").is_file():
        raise SystemExit("Frontend not built. Run Build-Windows.ps1 before packaging.")
    os.environ["FIXMATE_UI_ROOT"] = str(ui_root)
    import uvicorn
    from backend.main import app
    from collectors.telemetry_collector import TelemetryCollector
    from ml.train_model import train_model, MINIMUM_RECORDS

    stop = threading.Event()
    def collect():
        try:
            collector = TelemetryCollector(interval=5)
            next_train = 0.0
            while not stop.is_set():
                start = time.monotonic()
                try:
                    record = collector.collect_data()
                    collector.save_data(record)
                    collector.db.insert_metrics(record)
                    model = data_root / "models" / "anomaly_model.joblib"
                    if not model.exists() and start >= next_train:
                        next_train = start + 120
                        if collector.db.get_record_count() >= MINIMUM_RECORDS:
                            train_model()
                except Exception:
                    logging.exception("Telemetry or training failed; will retry")
                stop.wait(max(0, 5 - (time.monotonic() - start)))
        except Exception:
            logging.exception("Could not initialize telemetry")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", args.port))
        listener.listen(128)
        port = listener.getsockname()[1]
        url = f"http://127.0.0.1:{port}/"
        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port,
                                               loop="asyncio", http="h11", ws="none",
                                               access_log=False))
        def on_ready():
            while not server.started and not stop.wait(0.1):
                pass
            if server.started and not stop.is_set():
                print(f"Dashboard: {url}\nData stored locally in: {data_root}\n"
                      "Keep this window open. Press Ctrl+C to stop monitoring.", flush=True)
                threading.Thread(target=collect, daemon=True).start()
                if not args.no_browser:
                    webbrowser.open(url)
        threading.Thread(target=on_ready, daemon=True).start()
        try:
            server.run(sockets=[listener])
        finally:
            stop.set()

if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    run()
