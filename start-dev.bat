@echo off
setlocal

chcp 65001 >nul

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"
set "BACKEND_DIR=%ROOT%\backend"
set "FRONTEND_DIR=%ROOT%\frontend"
set "BACKEND_PY=%BACKEND_DIR%\.venv\Scripts\python.exe"

echo ==========================================
echo Hospital Medical Record System - One Click Start
echo Project Root: %ROOT%
echo ==========================================

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python not found in PATH.
    goto fail
)

where npm >nul 2>nul
if errorlevel 1 (
    echo [ERROR] npm not found in PATH.
    goto fail
)

where docker >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Docker not found in PATH.
    goto fail
)

if not exist "%BACKEND_DIR%\.env" (
    if exist "%BACKEND_DIR%\.env.example" (
        echo.
        echo [INFO] backend\.env not found, creating from .env.example...
        copy /Y "%BACKEND_DIR%\.env.example" "%BACKEND_DIR%\.env" >nul
    ) else (
        echo [ERROR] Missing backend\.env.example.
        goto fail
    )
)

if not exist "%BACKEND_PY%" (
    echo.
    echo [INFO] Backend virtual environment not found, creating...
    pushd "%BACKEND_DIR%"
    python -m venv .venv
    if errorlevel 1 (
        popd
        echo [ERROR] Failed to create backend virtual environment.
        goto fail
    )
    popd
)

echo.
echo [INFO] Installing backend dependencies...
pushd "%BACKEND_DIR%"
"%BACKEND_PY%" -m pip install -r requirements.txt
if errorlevel 1 (
    popd
    echo [ERROR] Failed to install backend dependencies.
    goto fail
)
popd

if not exist "%FRONTEND_DIR%\node_modules" (
    echo.
    echo [INFO] Frontend dependencies not found, installing...
    pushd "%FRONTEND_DIR%"
    call npm install
    if errorlevel 1 (
        popd
        echo [ERROR] Failed to install frontend dependencies.
        goto fail
    )
    popd
)

echo.
echo [INFO] Starting MySQL container...
pushd "%ROOT%"
docker compose up -d mysql
if errorlevel 1 (
    popd
    echo [ERROR] Failed to start MySQL container.
    goto fail
)
popd

echo.
set "START_BACKEND=1"
set "START_FRONTEND=1"

powershell -NoProfile -Command ^
  "$conn = Get-NetTCPConnection -State Listen -LocalPort 8000 -ErrorAction SilentlyContinue | Select-Object -First 1; " ^
  "if (-not $conn) { exit 1 }; " ^
  "$proc = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $conn.OwningProcess); " ^
  "if ($proc -and $proc.Name -eq 'python.exe' -and $proc.CommandLine -like '*uvicorn*app.main:app*') { exit 0 } else { exit 2 }"
if %errorlevel%==0 (
    set "START_BACKEND=0"
    echo [INFO] Backend is already running on 127.0.0.1:8000, skip starting a new one.
) else if not %errorlevel%==1 (
    echo [ERROR] Port 8000 is already in use by another process.
    goto fail
)

powershell -NoProfile -Command ^
  "$conn = Get-NetTCPConnection -State Listen -LocalPort 5173 -ErrorAction SilentlyContinue | Select-Object -First 1; " ^
  "if (-not $conn) { exit 1 }; " ^
  "$proc = Get-CimInstance Win32_Process -Filter ('ProcessId=' + $conn.OwningProcess); " ^
  "if ($proc -and $proc.Name -eq 'node.exe' -and $proc.CommandLine -like '*vite*') { exit 0 } else { exit 2 }"
if %errorlevel%==0 (
    set "START_FRONTEND=0"
    echo [INFO] Frontend is already running on 127.0.0.1:5173, skip starting a new one.
) else if not %errorlevel%==1 (
    echo [ERROR] Port 5173 is already in use by another process.
    goto fail
)

echo.
if "%START_BACKEND%"=="1" (
    echo [1/2] Starting backend...
    start "backend-api" cmd /k "cd /d ""%BACKEND_DIR%"" && ""%BACKEND_PY%"" -m uvicorn app.main:app --reload --reload-dir app --host 127.0.0.1 --port 8000"
) else (
    echo [1/2] Backend already running.
)

echo.
if "%START_FRONTEND%"=="1" (
    echo [2/2] Starting frontend...
    start "frontend-web" cmd /k "cd /d ""%FRONTEND_DIR%"" && npm run dev -- --host 127.0.0.1 --port 5173"
) else (
    echo [2/2] Frontend already running.
)

echo.
echo [OPEN] Opening correct browser pages...
start "" powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 3; Start-Process 'http://127.0.0.1:5173/login'"

echo.
echo Started:
echo - Backend root redirect: http://127.0.0.1:8000/
echo - Backend health: http://127.0.0.1:8000/api/health
echo - Frontend: http://127.0.0.1:5173/
echo.
echo Hot reload:
echo - Backend: enabled with uvicorn --reload
echo - Frontend: enabled by Vite dev server
echo.
echo Close the two new command windows to stop frontend and backend.
echo To stop MySQL, run: docker compose stop mysql
echo.
pause
exit /b 0

:fail
echo.
echo Start was not completed. Please fix the error above and try again.
echo.
pause
exit /b 1
