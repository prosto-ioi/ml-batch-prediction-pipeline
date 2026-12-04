@echo off
REM Wrapper used by Windows Task Scheduler (the Windows analogue of cron).
REM Moves into the project folder and runs one batch.
cd /d "%~dp0.."
if not exist logs mkdir logs

if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
) else (
    set "PY=python"
)

%PY% -m src.batch_predict >> logs\task_scheduler.log 2>&1
