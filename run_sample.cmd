@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    py -3.11 -m src.main
) else (
    python -m src.main
)

if not "%~1"=="--no-pause" (
    echo.
    echo Press any key to exit...
    pause >nul
)
