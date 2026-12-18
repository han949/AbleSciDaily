param([ValidatePattern("(?-i)^[a-z][a-z0-9_-]{0,30}$")][string]$Account="default")
$ErrorActionPreference="Stop"
. "$PSScriptRoot\profile.ps1"
if (!(Test-Path "$PSScriptRoot\.venv\Scripts\pythonw.exe")) { throw "Create .venv first" }
if (!(Test-Path "$env:LOCALAPPDATA\AbleSciDaily")) { New-Item -ItemType Directory "$env:LOCALAPPDATA\AbleSciDaily" | Out-Null }
$action=New-ScheduledTaskAction -Execute "$PSScriptRoot\.venv\Scripts\pythonw.exe" -Argument ('"'+$PSScriptRoot+'\checkin.py" --profile '+$Account) -WorkingDirectory $PSScriptRoot
$triggers=foreach($hour in '08:35','13:35','20:35'){New-ScheduledTaskTrigger -Daily -At $hour}
$settings=New-ScheduledTaskSettingsSet -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Minutes 4)
$principal=New-ScheduledTaskPrincipal -UserId ([System.Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $name -Action $action -Trigger $triggers -Settings $settings -Principal $principal
Start-ScheduledTask -TaskName $name
