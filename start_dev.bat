@echo off
REM Simple Table POS - development mode
REM Runs backend (8000) + frontend dev server (5173)
REM Open http://localhost:5173 in your browser

echo [Simple Table POS] starting development mode...

set "ROOT=%~dp0"
set "PY=%ROOT%backend\.venv\Scripts\python.exe"

if not exist "%PY%" (
  echo [setup] creating backend virtual environment...
  python -m venv "%ROOT%backend\.venv"
  "%PY%" -m pip install --upgrade pip
  "%PY%" -m pip install -r "%ROOT%backend\requirements.txt"
)

if not exist "%ROOT%frontend\node_modules" (
  echo [setup] installing frontend dependencies...
  pushd "%ROOT%frontend"
  call npm install
  popd
)

start "POS-Backend" cmd /k ""%PY%" "%ROOT%backend\run.py""
timeout /t 2 >nul
start "POS-Frontend" cmd /k "cd /d "%ROOT%frontend" && npm run dev"

echo.
echo Backend:  http://localhost:8000
echo Frontend: http://localhost:5173   (open this one)
echo.
