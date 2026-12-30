# FixMate AI

**Local-first Windows system diagnostics and anomaly detection**

FixMate AI is a full-stack Windows diagnostics prototype that helps users understand why their computer may be slowing down, running low on storage, or exhibiting unusual resource usage. It combines live system monitoring, deterministic diagnostic rules, an unsupervised machine learning model, and a locally hosted language model in a React dashboard.

The application provides explanations and recommendations; it does not automatically delete files or terminate processes.
## Application Showcase

Screenshots captured from the running local application
using actual system telemetry.

### System Overview

![System Overview](screenshots/dashboard.png)

Real-time CPU, RAM, storage and battery monitoring,
with a rule-based system condition score.

### Machine Learning Anomaly Detection

![ML Anomaly Detection](screenshots/anomaly.png)

Isolation Forest analysis using historical system
telemetry and chronological holdout evaluation.

### Battery Health

![Battery Health](screenshots/battery.png)

Battery capacity, estimated health, degradation
and charge cycle analysis.

### Storage Analyzer

![Storage Analysis](screenshots/storage.png)

Storage utilization and read-only analysis of file
categories and personal folders.

### AI Assistant

![AI Assistant](screenshots/assistant.png)

System-aware troubleshooting assistant with direct
system readings and local LLM integration.
## Features

| Module | Function |
| --- | --- |
| System overview | Live CPU, memory, drive utilization, battery charge, and a rule-based condition score |
| Performance | Current-session CPU and memory charts |
| Diagnostics | Resource threshold violations, supporting evidence, and recommendations |
| Process manager | CPU and memory usage by running process, with sorting and filtering |
| Storage analyzer | File-category breakdown and large files in selected personal folders; read-only scan |
| Battery health | Windows battery report capacity, charge, and cycle count when available |
| Windows event logs | Recent system and application warning/error/critical event metadata |
| Anomaly detection | Isolation Forest model trained on locally collected telemetry |
| AI assistant | System-context answers using Qwen 2.5 3B through Ollama, with direct readings and rule-based fallback |
| Device information | Operating system and hardware information |

## Architecture

```mermaid
flowchart LR
    W["Windows device"] --> C["Python collectors"]
    C --> API["FastAPI backend"]
    C --> T["Telemetry collector"]
    T --> DB[("Local SQLite database")]
    DB --> P["Preprocessing"]
    P --> M["Isolation Forest training"]
    M --> A["Anomaly detector"]
    C --> A
    C --> R["Rule engine and condition score"]
    R --> API
    A --> API
    DB --> API
    API <--> UI["React / TypeScript dashboard"]
    API <--> AS["AI assistant"]
    AS <--> O["Local Ollama / Qwen 2.5 3B"]
```

The frontend uses REST requests to retrieve readings from the local backend. Telemetry is collected independently of the browser and stored in SQLite. The rule engine evaluates fixed resource thresholds, while Isolation Forest detects patterns that differ from historical observations. These are complementary signals, not interchangeable definitions of hardware health.

## Technology stack

- **Frontend:** React, TypeScript, Vite, React Router, Recharts, Lucide React, CSS
- **Backend:** Python, FastAPI, Uvicorn
- **Monitoring:** psutil, Windows system utilities, Windows event logs
- **Database:** SQLite
- **Machine learning:** scikit-learn, pandas, NumPy, joblib
- **Local language model:** Ollama, Qwen 2.5 3B
- **Version control:** Git

## Project structure

```text
FixMate-AI/
├── assistant/          Local AI integration
├── backend/            REST API
├── collectors/         Telemetry and Windows diagnostics
├── database/           SQLite management and import utilities
├── diagnostics/        Rules and system condition score
├── frontend/           React web application
│   ├── public/         Favicon and public assets
│   └── src/
│       └── components/
├── ml/                 Preprocessing, training and inference
├── data/               Local data (not tracked)
├── models/             Generated models (not tracked)
├── reports/            Local reports (not tracked)
├── requirements.txt
└── README.md
```

## Local setup

### Prerequisites

- Windows 11
- Python 3.11 (developed with Python 3.11.9)
- Node.js and npm (developed with Node.js 22.24.0 and npm 10.9.9)
- Git
- Ollama for local language model responses

Use PowerShell from the project root after obtaining the repository. The requirements file is a pinned development-environment snapshot.

### 1. Install backend dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
New-Item -ItemType Directory -Force -Path data, models, reports
```

### 2. Install frontend dependencies

```powershell
cd frontend
npm ci
cd ..
```

### 3. Prepare the optional local AI model

Install Ollama separately if required, then start its local service or desktop application.

```powershell
ollama pull qwen2.5:3b
ollama list
```

The language model is not included in the repository.

### 4. Start FixMate AI

Use three separate PowerShell terminals. The backend and collector commands must run from the project root with the virtual environment activated.

**Terminal 1: Backend**

```powershell
.\.venv\Scripts\Activate.ps1
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2: Telemetry collector**

```powershell
.\.venv\Scripts\Activate.ps1
python -m collectors.telemetry_collector
```

**Terminal 3: Frontend**

```powershell
cd frontend
npm run dev
```

- Dashboard: http://localhost:5173
- Interactive API documentation: http://127.0.0.1:8000/docs

Keep the required terminals running. Use Ctrl+C in each terminal when finished.

Local data and trained models are intentionally excluded from Git. A new installation must generate its own telemetry and train its own anomaly detector. If an endpoint is unavailable, check the backend terminal and the API documentation. The fresh-clone installation procedure should be verified on a separate Windows environment before a public release.

## Machine learning

The anomaly detector uses Isolation Forest, an unsupervised learning algorithm. Its input features are:

- CPU usage percentage
- RAM usage percentage
- Running process count

The preprocessing pipeline cleans invalid or missing readings and prepares chronological telemetry. The model uses an earlier training segment and a later, unlabeled holdout, with a contamination setting of 0.05.

To train a model, first collect at least 300 usable telemetry records across varied normal workloads, including idle use and ordinary multitasking. Then execute from the project root:

```powershell
python -m ml.train_model
```

Generated model files remain local. The model decision score is not a probability; negative scores indicate unusual observations relative to the learned distribution.

### Recorded development evaluation

One recorded development run on 30 December 2026 produced the following results:

| Metric | Value |
| --- | ---: |
| Total usable records | 1,421 |
| Training records | 1,136 |
| Chronological holdout records | 285 |
| Typical predictions | 197 |
| Unusual predictions | 88 |
| Holdout anomaly rate | 30.88% |
| Rule-flagged holdout records | 11 |
| Contamination setting | 0.05 |

These figures describe one unlabeled evaluation, not classification accuracy. An unusual observation is not necessarily a failure, and a high holdout anomaly rate may reflect changed workloads or a sensitive model. Real-world fault detection requires independently labeled evaluation data.

## API overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/system` | Device information |
| GET | `/api/metrics` | Live telemetry |
| GET | `/api/dashboard` | Dashboard metrics, diagnostics and condition score |
| GET | `/api/history` | Stored telemetry history |
| GET | `/api/diagnostics` | Rule-based findings |
| GET | `/api/battery` | Battery status |
| GET | `/api/battery-health` | Battery capacity analysis |
| GET | `/api/event-logs` | Windows event metadata |
| GET | `/api/storage` | Storage status |
| GET | `/api/storage-analysis` | Personal-folder storage analysis |
| GET | `/api/processes` | Process utilization |
| GET | `/api/anomaly` | Model prediction and metadata |
| POST | `/api/assistant` | System-context question and answer |

Example assistant request (PowerShell):

```powershell
$body = @{ question = "How much free storage do I have?" } | ConvertTo-Json
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/assistant" -Method Post -ContentType "application/json" -Body $body -TimeoutSec 150
```

## Frontend performance

The dashboard uses route-level lazy loading and a separately loaded performance chart. In a recorded local production build:

| Metric | Before | After |
| --- | ---: | ---: |
| Main JavaScript bundle | 716.81 kB | 279.18 kB |
| Gzipped main bundle | 209.11 kB | 89.45 kB |

The main bundle decreased by approximately 61%. This is a bundle-size comparison, not a measured page-load speed improvement or a reduction in all application JavaScript.

Build the frontend:

```powershell
cd frontend
npm run build
```

## Validation

The development workflow included manual testing of dashboard pages and successful TypeScript and Vite production builds. To reproduce the manual checks:

- Confirm live readings refresh and performance charts populate.
- Verify diagnostics, process search, storage scan, battery report and event filters.
- Check model-unavailable and model-available states.
- Ask the assistant about free storage and compare the answer with dashboard readings.
- Stop the backend and confirm the frontend reports the disconnected state.
- Verify route navigation, mobile layout and favicon.

A comprehensive automated test suite and independent fresh-install validation have not yet been established.

## Privacy and limitations

- The intended setup is local development with the backend bound to loopback. Do not expose diagnostic endpoints or Ollama publicly.
- Process names, file paths, event records and hardware details may be sensitive. Local databases, reports and generated models are excluded from version control.
- Only monitor computers you own or have permission to monitor.
- System condition scores use resource-based rules; they are not physical hardware health measurements.
- Battery capacity estimates depend on data reported by Windows and the device.
- AI recommendations may be incomplete or wrong. Review findings and back up important data before making changes.
- A cloud-hosted backend would monitor its host, not the visitor's laptop. A public version requires a separate authorized local collection design and a security and privacy review.

The privacy policy and terms pages in the frontend are local-development drafts, not finalized public service terms.

## Project status

This is a locally running portfolio prototype. Public deployment, a custom domain, finalized legal pages and deployment validation remain future work.


## Windows beta distribution

See [Windows release instructions](WINDOWS-RELEASE.md) for the launcher, installer build and GitHub Pages landing site. This beta requires Windows testing before distribution.
