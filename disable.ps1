param([ValidatePattern("(?-i)^[a-z][a-z0-9_-]{0,30}$")][string]$Account="default")
. "$PSScriptRoot\profile.ps1"
Disable-ScheduledTask -TaskName $name
