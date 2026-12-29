@echo off
cd /d "%~dp0"
chcp 65001 >nul
py -3 -c "import sys; assert sys.version_info >= (3,11)" >nul 2>&1
if errorlevel 1 (
    echo Требуется Python 3.11 или новее с Windows py launcher.
    pause
    exit /b 1
)
py -3 -B helper15.py
pause
