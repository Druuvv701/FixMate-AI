# FixMate AI Windows beta release

This is a release preparation overlay for your current repository. It preserves the UI and diagnostics, adds a same-origin frontend and Windows packaging, and creates a public landing page in `docs/`.

## Developer test (on your own Windows laptop first)

1. Stop the previous backend, Vite and telemetry terminals (Ctrl+C).
2. In the repository root, ensure the existing Python .venv and Node environment are installed.
3. Double-click `Start-FixMate.cmd`. The browser opens a free loopback port. Keep the console open; press Ctrl+C to stop.
4. The frontend uses the bundled build, and the launcher records telemetry in `%LOCALAPPDATA%\FixMateAI\data`. The existing development data and models remain untouched. Anomaly training starts only after 300 usable records with sufficient variety (roughly 25 minutes or longer at 5-second intervals). It is an experimental local baseline, not a malware detector. 
5. Test every page, reload a deep route, verify the assistant direct readings, and check the fallback without Ollama. For optional local AI, install Ollama separately and run `ollama pull qwen2.5:3b` (multi-GB download). No Ollama or Node installation is needed to use basic packaged diagnostics.
6. Install **Inno Setup 6** from https://jrsoftware.org/isinfo.php (build machine only). Run in PowerShell from repository root:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\packaging\Build-Windows.ps1
```

The script builds Vite, bundles Python and libraries with PyInstaller and compiles the installer. Output: `dist\installer\FixMate-AI-Setup.exe`. This is a beta unsigned installer and must be tested on Windows; do not bypass your antivirus.

## Fresh install test

Use a second Windows x64 machine with no Python/Node installation. Install as a standard user, run from Start, check all pages, close the console and verify the backend stops. Check no personal development files are present. Test uninstall; personal telemetry is intentionally retained in LocalAppData until the user deletes it after backup.

## Publish

Commit reviewed source changes, including the docs folder and packaging scripts (not dist, .venv, data or models). Push main. On GitHub in Settings → Pages, choose Deploy from a branch, select main and /docs and save. Your landing page address should be https://druuvv701.github.io/FixMate-AI/ once Pages finishes deploying.

On GitHub Releases create a prerelease tag `v1.0.0-beta.1`; attach the verified `FixMate-AI-Setup.exe` and document known beta limitations. The landing page points to Releases so it will not offer a nonexistent direct installer.

## Beta boundaries

The public page is informational and does not connect to a visitor's hardware. The installed app binds to loopback only, rejects cross-site browser API calls, and saves local telemetry. No application code has been deliberately added to transmit those readings online. Only install on devices you own or have permission to monitor. Close the console to stop sampling. Uninstall leaves your local data; delete the FixMateAI folder under LocalAppData only if you no longer need it. The existing in-app legal pages are development drafts; review them before any broad public release. Any unsigned beta has to be independently tested on Windows.
