param([string]$Script="Bake",[string]$Job="")
$ErrorActionPreference='Stop'
$project=Split-Path -Parent $PSScriptRoot
if (-not $env:TAJRISH_ENGINE){$env:TAJRISH_ENGINE=Join-Path $env:USERPROFILE "Epic Games\UE_5.9"}
$auto=Join-Path $env:LOCALAPPDATA "Tajrish\Work\SDK"
if (Test-Path -LiteralPath $auto){$env:UE_SDKS_ROOT=$auto}
$Editor=Join-Path $env:TAJRISH_ENGINE 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$env:TAJRISH_JOB=$Job
& $Editor "$project\Tajrish.uproject" "-run=pythonscript" "-script=$PSScriptRoot\$Script.py" -unattended -nullrhi -nosound -nop4 -nosplash -NoAnalytics -stdout -FullStdOutLogOutput -NoLiveCoding
if ($LASTEXITCODE -ne 0){throw "Asset cook failed $LASTEXITCODE"}
