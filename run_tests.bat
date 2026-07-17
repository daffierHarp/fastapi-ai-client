@echo off
REM run_tests.bat — run all backend and frontend unit tests
setlocal
set ROOT=%~dp0
set BACKEND=%ROOT%backend
set FRONTEND=%ROOT%frontend

echo === Running Backend Unit Tests ===
cd /d %BACKEND%
if not exist venv (
    echo Error: Backend virtual environment not found. Please run setup_dev_env.ps1 first.
    exit /b 1
)
call venv\Scripts\activate
call pytest -v
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Backend tests failed!
    exit /b %ERRORLEVEL%
)

echo === Running Frontend Unit Tests ===
cd /d %FRONTEND%
if not exist node_modules (
    echo Error: Frontend node_modules not found. Please run setup_dev_env.ps1 first.
    exit /b 1
)
call npm run test:run
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Frontend tests failed!
    exit /b %ERRORLEVEL%
)

echo === [SUCCESS] All unit tests passed! ===
endlocal
