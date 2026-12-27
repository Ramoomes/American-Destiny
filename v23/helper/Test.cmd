@echo off
set PYTHONUTF8=1
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (python Helper.py) else (py -3 Helper.py)
pause
