@echo off
REM run.bat — backend (uvicorn, no reload) + frontend (built preview)
setlocal
set ROOT=%~dp0
set BACKEND=%ROOT%backend
set FRONTEND=%ROOT%frontend

echo Building frontend...
cd /d %FRONTEND%
call npm run build

start "backend" cmd /k "cd /d %BACKEND% && call venv\Scripts\activate && uvicorn main:app --port 8000"
start "frontend" cmd /k "cd /d %FRONTEND% && npm run preview -- --port 5173"

echo Backend: http://localhost:8000   Frontend: http://localhost:5173
endlocal
