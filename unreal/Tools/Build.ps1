param([ValidateSet('Editor','Development','Shipping')][string]$Flavor='Editor')
$ErrorActionPreference='Stop'
$project = Split-Path -Parent $PSScriptRoot
if (-not $env:TAJRISH_ENGINE){$env:TAJRISH_ENGINE=Join-Path $env:USERPROFILE "Epic Games\UE_5.9"}
$auto=Join-Path $env:LOCALAPPDATA "Tajrish\Work\SDK"
if (Test-Path -LiteralPath $auto){$env:UE_SDKS_ROOT=$auto}
$build=Join-Path $env:TAJRISH_ENGINE 'Engine\Build\BatchFiles\Build.bat'
$target='Tajrish'
if($Flavor -eq 'Editor'){$target='TajrishEditor';$Flavor='Development'}
& $build $target Win64 $Flavor "-Project=$project\Tajrish.uproject" -WaitMutex -NoHotReloadFromIDE -NoUBA -MaxParallelActions=5
if ($LASTEXITCODE -ne 0){throw "UE build failed $LASTEXITCODE"}
