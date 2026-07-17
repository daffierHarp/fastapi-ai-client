@echo off
REM run_dev.bat — backend (uvicorn --reload) + frontend (vite dev)
setlocal
set ROOT=%~dp0
set BACKEND=%ROOT%backend
set FRONTEND=%ROOT%frontend

start "backend-dev" cmd /k "cd /d %BACKEND% && call venv\Scripts\activate && uvicorn main:app --reload --port 8000"
start "frontend-dev" cmd /k "cd /d %FRONTEND% && npm run dev"

echo Backend: http://localhost:8000   Frontend: http://localhost:5173
endlocal
