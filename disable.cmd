@echo off
cd /d "%~dp0"
set "account=%~1"
if not defined account set "account=default"
powershell.exe -NoProfile -File "disable.ps1" -Account "%account%"
pause
