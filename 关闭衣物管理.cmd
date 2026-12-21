@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0stop_manager.ps1"
if errorlevel 1 (
    echo Shutdown failed. See work\logs\student-clothing-manager.err.log
    pause
)
endlocal
