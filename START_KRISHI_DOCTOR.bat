@echo off
title KRISHI DOCTOR Launcher
cd /d "%~dp0"

echo ============================================
echo    KRISHI DOCTOR - Starting Servers...
echo ============================================
echo.

echo [1/2] Starting FastAPI Backend on http://127.0.0.1:8000 ...
start "KRISHI DOCTOR Backend" cmd /k "cd /d "%~dp0" && .\venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak >nul

echo [2/2] Starting React Frontend on http://localhost:5173 ...
start "KRISHI DOCTOR Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"

timeout /t 4 /nobreak >nul

echo Opening http://localhost:5173 in your browser...
start "" http://localhost:5173

echo.
echo Both servers started! Keep the Backend and Frontend windows open.
echo Close those windows anytime to stop KRISHI DOCTOR.
pause
