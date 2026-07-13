@echo off
setlocal

set "ROOT=%~dp0"
set "PYTHON=%ROOT%backend\.venv\Scripts\python.exe"
if not exist "%PYTHON%" (
  echo [ERROR] Backend environment not found. Run the setup steps in README.md first.
  pause
  exit /b 1
)

set "MATRIX_PRODUCT_PROFILE=safe_lead_tracker"
set "SCHEDULER_AUTOSTART=false"
set "MONITOR_AUTOSTART=false"
cd /d "%ROOT%backend"
"%PYTHON%" -m uvicorn app.main:app --host 127.0.0.1 --port 8020

endlocal
