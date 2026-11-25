@echo off
SETLOCAL ENABLEDELAYEDEXPANSION

REM --- Konfigurasi ---
SET VIRTUAL_OFFICE_DIR="D:/virtual-office"
SET LOG_DIR="%VIRTUAL_OFFICE_DIR%/logs"
SET 9ROUTER_PATH=C:\Users\Dede\AppData\Roaming\npm\9router.cmd

REM --- Buat direktori logs jika belum ada ---
IF NOT EXIST %LOG_DIR% (
    mkdir %LOG_DIR%
)

REM --- Mulai 9Router ---
echo Starting 9router...
start "9Router" /B cmd /c %9ROUTER_PATH% > %LOG_DIR%\9router.log 2>&1

REM --- Mulai Hermes Gateway (Production Port 18790) ---
echo Starting Hermes Gateway...
start "HermesAdapter" /B cmd /c "cd /d %VIRTUAL_OFFICE_DIR% && set HERMES_ADAPTER_PORT=18790 && node server/hermes-gateway-adapter.js --port 18790" > %LOG_DIR%\adapter.log 2>&1

REM --- Mulai Dashboard (Port 3000) ---
echo Starting Dashboard...
start "Dashboard" /B cmd /c "cd /d %VIRTUAL_OFFICE_DIR% && npm run dev -- -p 3000" > %LOG_DIR%\dashboard.log 2>&1

echo Auto-start script finished. Services running in background.
ENDLOCAL
