@echo off
setlocal

set "ROOT=%~dp0"
set "MATRIX_PRODUCT_PROFILE=safe_lead_tracker"
set "SCHEDULER_AUTOSTART=false"
set "MONITOR_AUTOSTART=false"
cd /d "%ROOT%frontend"
call npm run tauri:dev

endlocal
