param([ValidateSet('Editor','Development','Shipping')][string]$Flavor='Editor', [switch]$LowDisk)
$ErrorActionPreference='Stop'
$project = Split-Path -Parent $PSScriptRoot
if (-not $env:TAJRISH_ENGINE){$env:TAJRISH_ENGINE=Join-Path $env:USERPROFILE "Epic Games\UE_5.9"}
$auto=Join-Path $env:LOCALAPPDATA "Tajrish\Work\SDK"
if (Test-Path -LiteralPath $auto){$env:UE_SDKS_ROOT=$auto}
$build=Join-Path $env:TAJRISH_ENGINE 'Engine\Build\BatchFiles\Build.bat'
$target='Tajrish'
if($Flavor -eq 'Editor'){$target='TajrishEditor';$Flavor='Development'}
# Keep the usual symbols and precompiled headers unless space is limited.
$flags = @('-MaxParallelActions=5')
if ($LowDisk) {
    $flags = @('-MaxParallelActions=4','-NoPCH','-NoSharedPCH','-NoDebugInfo','-NoLinkerDebugInfo')
}
& $build $target Win64 $Flavor "-Project=$project\Tajrish.uproject" -WaitMutex -NoHotReloadFromIDE -NoUBA @flags
if ($LASTEXITCODE -ne 0){throw "UE build failed $LASTEXITCODE"}
