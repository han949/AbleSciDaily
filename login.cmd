@echo off
cd /d "%~dp0"
set "account=%~1"
if not defined account set "account=default"
".venv\Scripts\python.exe" checkin.py --login --profile "%account%"
pause
