@echo off
setlocal
cd /d "%~dp0"

echo ========================================
echo          DAO GOVERNANCE DEMO
echo ========================================

if not exist ".venv\Scripts\python.exe" (
    echo ERROR: Python virtual environment not found.
    pause
    exit /b 1
)

set "PYTHON=.venv\Scripts\python.exe"

echo.
echo [1/4] Running automated tests...
"%PYTHON%" -m pytest tests/ -q
if errorlevel 1 goto failed

echo.
echo [2/4] Running DAO simulation...
"%PYTHON%" -m src.final_demo
if errorlevel 1 goto failed

echo.
echo [3/4] Reproducing Yam DAO experiments...
"%PYTHON%" -m src.reproduce_yam_experiment
if errorlevel 1 goto failed

echo.
echo [4/4] Starting Streamlit dashboard...
echo Open: http://localhost:8501
"%PYTHON%" -m streamlit run app.py

exit /b %errorlevel%

:failed
echo.
echo ERROR: Demo validation failed.
pause
exit /b 1
