@echo off
REM Registers a Windows scheduled task that runs the batch job every 5 minutes.
REM Run once from the project folder:   scheduling\setup_windows_task.bat
REM Remove it later with:               schtasks /Delete /TN "BatchPredictionPipeline" /F
REM Run it right now (test):            schtasks /Run /TN "BatchPredictionPipeline"

set "SCRIPT=%~dp0run_batch.bat"
schtasks /Create /TN "BatchPredictionPipeline" /TR "\"%SCRIPT%\"" /SC MINUTE /MO 5 /F
echo.
echo Task created. Check it with:  schtasks /Query /TN "BatchPredictionPipeline"
