param([string] $EngineRoot = (Join-Path $env:USERPROFILE "Epic Games\UE_5.9"))
$ErrorActionPreference = 'Stop'
$editor = Join-Path $EngineRoot "Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
if (-not (Test-Path -LiteralPath $editor)) { throw "UnrealEditor-Cmd.exe missing from $EngineRoot" }
$test = Join-Path $env:LOCALAPPDATA 'Tajrish\RouteTest'
New-Item -ItemType Directory -Force -Path "$test\Content","$test\Config" | Out-Null
$project = Join-Path $test "TajrishRouteCheck.uproject"
'{"FileVersion":3,"EngineAssociation":"5.9","Plugins":[{"Name":"PythonScriptPlugin","Enabled":true}]}' | Set-Content -LiteralPath $project -Encoding ascii
$env:TAJRISH_PLAN_DIR = $PSScriptRoot
$env:TAJRISH_REPORT = Join-Path $test ("result-" + [guid]::NewGuid().ToString("N") + ".json")
$script = Join-Path $PSScriptRoot 'check_in_unreal.py'
& $editor $project -run=pythonscript "-script=$script" -unattended -nullrhi -nosound -nop4 -nosplash -NoAnalytics -stdout -FullStdOutLogOutput 2>&1 | Tee-Object -FilePath "$test\commandlet.log" | Select-String -Pattern 'TAJRISH_ROUTE_|Error:|Traceback|Fatal error|LogExit: Exiting'
if ($LASTEXITCODE -ne 0 -or -not (Test-Path $env:TAJRISH_REPORT)) { throw "Unreal route check failed. See $test\commandlet.log" }
Copy-Item -LiteralPath $env:TAJRISH_REPORT -Destination (Join-Path $PSScriptRoot "Unreal-check.json")
Get-Content -LiteralPath $env:TAJRISH_REPORT
