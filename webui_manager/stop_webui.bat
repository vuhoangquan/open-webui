@echo off
echo Stopping Open WebUI processes...

REM Kill all python processes running open-webui
for /f "tokens=2" %%i in ('tasklist /FI "IMAGENAME eq python.exe" /FO csv ^| findstr /i python') do (
    for /f "tokens=*" %%j in ('wmic process where "ProcessId=%%~i" get CommandLine /format:value 2^>nul ^| findstr /i open-webui') do (
        echo Killing Open WebUI process PID: %%~i
        taskkill /F /PID %%~i 2>nul
    )
)

REM Kill any remaining uvicorn processes
for /f "tokens=2" %%i in ('tasklist /FI "IMAGENAME eq python.exe" /FO csv ^| findstr /i python') do (
    for /f "tokens=*" %%j in ('wmic process where "ProcessId=%%~i" get CommandLine /format:value 2^>nul ^| findstr /i uvicorn') do (
        echo Killing uvicorn process PID: %%~i
        taskkill /F /PID %%~i 2>nul
    )
)

REM Try to kill any open-webui.exe if it exists
taskkill /F /IM "open-webui.exe" 2>nul

echo Done stopping Open WebUI processes.