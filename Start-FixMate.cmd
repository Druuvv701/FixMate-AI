@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Python environment not found. Set up the project first.
    pause
    exit /b 1
)
echo Building frontend...
pushd frontend
if not exist "node_modules" (
    call npm.cmd ci
    if errorlevel 1 goto :failed
)
call npm.cmd run build
if errorlevel 1 goto :failed
popd
".venv\Scripts\python.exe" launch_fixmate.py
if errorlevel 1 pause
exit /b
:failed
popd
echo Frontend build failed.
pause
exit /b 1
