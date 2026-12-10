@echo off
REM Simple Table POS - release build (React build -> PyInstaller EXE)
setlocal

set "ROOT=%~dp0"
set "PY=%ROOT%backend\.venv\Scripts\python.exe"

echo [1/4] checking backend venv / dependencies...
if not exist "%PY%" (
  python -m venv "%ROOT%backend\.venv"
  "%PY%" -m pip install --upgrade pip
)
"%PY%" -m pip install -r "%ROOT%backend\requirements.txt"
"%PY%" -m pip install pyinstaller

echo [2/4] building frontend...
pushd "%ROOT%frontend"
if not exist node_modules ( call npm install )
call npm run build
popd

echo [3/4] building EXE with PyInstaller...
pushd "%ROOT%backend"
"%PY%" -m PyInstaller --noconfirm SimpleTablePOS.spec
popd

echo [4/4] assembling release folder...
set "DIST=%ROOT%release\SimpleTablePOS"
if exist "%DIST%" rmdir /s /q "%DIST%"
mkdir "%DIST%"
copy "%ROOT%backend\dist\SimpleTablePOS.exe" "%DIST%\" >nul
mkdir "%DIST%\data" 2>nul
mkdir "%DIST%\backup" 2>nul
mkdir "%DIST%\logs" 2>nul
mkdir "%DIST%\config" 2>nul
copy "%ROOT%README.txt" "%DIST%\" >nul 2>nul

echo.
echo Done. Release folder: %DIST%
echo Run SimpleTablePOS.exe to start.
endlocal
