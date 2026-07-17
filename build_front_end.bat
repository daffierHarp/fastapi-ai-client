@echo off
REM build_front_end.bat — runs frontend build to verify components compile
setlocal
set ROOT=%~dp0
set FRONTEND=%ROOT%frontend

echo === Building Frontend ===
cd /d %FRONTEND%
if not exist node_modules (
    echo Error: Frontend node_modules not found. Please run setup_dev_env.ps1 first.
    exit /b 1
)
call npm run build
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Frontend build failed!
    exit /b %ERRORLEVEL%
)

echo === [SUCCESS] Frontend built successfully! ===
endlocal
