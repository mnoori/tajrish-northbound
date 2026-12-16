param([string]$Archive="",[switch]$Incremental,[switch]$SkipBuild)
$ErrorActionPreference='Stop'
$project=Split-Path -Parent $PSScriptRoot
if(-not $Archive){$Archive=Join-Path (Split-Path -Parent $project) 'Second Sun'}
if (-not $env:TAJRISH_ENGINE){$env:TAJRISH_ENGINE=Join-Path $env:USERPROFILE "Epic Games\UE_5.9"}
$auto=Join-Path $env:LOCALAPPDATA "Tajrish\Work\SDK"
if(Test-Path -LiteralPath $auto){$env:UE_SDKS_ROOT=$auto}
$automation=Join-Path $env:TAJRISH_ENGINE 'Engine\Build\BatchFiles\RunUAT.bat'
if(!$SkipBuild){
    & "$PSScriptRoot\Build.ps1" Editor
    & "$PSScriptRoot\Build.ps1" Shipping
}
$cookArgs=@('BuildCookRun',"-project=$project\Tajrish.uproject",'-nop4','-platform=Win64','-targetplatform=Win64','-clientconfig=Shipping','-skipbuild','-nocompileeditor','-skipbuildeditor','-cook','-stage','-pak','-iostore','-compressed','-nodebuginfo','-archive',"-archivedirectory=$Archive",'-unattended','-utf8output','-NoAnalytics')
if($Incremental){$cookArgs+='-iterativecooking'}
& $automation @cookArgs
if ($LASTEXITCODE -ne 0){throw "Packaging failed $LASTEXITCODE"}
$exe=Join-Path $Archive 'Windows\Tajrish.exe'
if(!(Test-Path -LiteralPath $exe)){throw "Missing executable $exe"}
Write-Output "Ready $exe"
