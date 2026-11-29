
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
echo [1/8] Running automated tests...
"%PYTHON%" -m pytest tests/ -q
if errorlevel 1 goto failed

echo.
echo [2/8] Running DAO simulation...
"%PYTHON%" -m src.final_demo
if errorlevel 1 goto failed

echo.
echo [3/8] Reproducing Yam DAO experiments...
"%PYTHON%" -m src.reproduce_yam_experiment
if errorlevel 1 goto failed

echo.
echo [4/8] Running Replicator Dynamics...
"%PYTHON%" -m src.replicator_dynamics
if errorlevel 1 goto failed

echo.
echo [5/8] Running ESS analysis...
"%PYTHON%" -m src.ess_analysis
if errorlevel 1 goto failed

echo.
echo [6/8] Running fixed network simulation...
"%PYTHON%" -c "import pandas as pd; from src.network_coupled_simulation import run_network_coupled_simulation; pd.DataFrame(run_network_coupled_simulation(rounds=1000)).to_csv('data/simulated/network_1000_rounds.csv', index=False)"
if errorlevel 1 goto failed

echo.
echo [7/8] Running dynamic NetworkX simulation...
"%PYTHON%" -m src.dynamic_network_simulation
if errorlevel 1 goto failed

echo.
echo [8/8] Starting Streamlit dashboard...
echo ========================================
echo ALL DEMO VALIDATIONS PASSED
echo Open: http://localhost:8501
echo ========================================

"%PYTHON%" -m streamlit run app.py

exit /b %errorlevel%

:failed
echo.
echo ERROR: Demo validation failed.
pause
exit /b 1
