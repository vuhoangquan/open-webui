@echo off
chcp 65001 > nul
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
call conda activate %1
if errorlevel 1 (
    echo Error: Failed to activate conda environment %1
    exit /b 1
)
open-webui serve