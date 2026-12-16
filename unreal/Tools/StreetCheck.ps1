[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Name,
    [string]$Scene="-TJDemo=open -TJStreetTest -TJCase=turn -TJStart=715 -TJD=-2.82 -TJV=3.34 -TJLens=1",
    [string]$Executable="",
    [string]$Destination="",
    [string]$Step="0.033333333333333333",
    [int]$Frames=298,
    [int]$Width=1536,
    [int]$Height=864,
    [switch]$Render,
    [switch]$Sound,
    [switch]$WallClock
)
$ErrorActionPreference='Stop'
$project=Split-Path -Parent $PSScriptRoot
if(!$Destination){$Destination=Join-Path $env:LOCALAPPDATA 'Tajrish\Work\Northbound'}
if(!$env:TAJRISH_ENGINE){$env:TAJRISH_ENGINE=Join-Path $env:USERPROFILE 'Epic Games\UE_5.9'}
$null=New-Item -Path $Destination -ItemType Directory -Force
$prefix=""
if(!$Executable){
    $Executable=Join-Path $env:TAJRISH_ENGINE 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
    $prefix='"'+$project+'\Tajrish.uproject" -game -NoLiveCoding '
}
$gfx=if($Render){"-RenderOffscreen -windowed -ForceRes -ResX=$Width -ResY=$Height"}else{"-nullrhi"}
$snd=if(!$Sound){"-nosound"}else{"-AudioMixer -TJMix -DeterministicAudio"}
$timebase=if($WallClock){""}else{"-TJDt=$Step"}
$command="$prefix $gfx -Unattended -NoSoundOnFocusLoss -NoSplash -NoP4 -NoAnalytics -NoScreenMessages -NoLogTimes -TJShot=$Name -TJOut=`"$Destination`" -TJTiming -TJFrames=$Frames $timebase $snd $Scene -stdout -FullStdOutLogOutput"
Write-Output "$Executable $command"
$o=Join-Path $Destination ($Name+'.engine.log')
$e=Join-Path $Destination ($Name+'.stderr.log')
$stamp=Get-Date
$proc=Start-Process -FilePath $Executable -WindowStyle Hidden -WorkingDirectory (Split-Path -Parent $Executable) -ArgumentList $command -RedirectStandardOutput $o -RedirectStandardError $e -Wait -PassThru
if($proc.ExitCode -ne 0){Get-Content -LiteralPath $o -Tail 12; throw "Street run $Name failed $($proc.ExitCode)"}
$results=Get-ChildItem -LiteralPath $Destination -File -Filter ($Name+'*') | Where-Object { $_.LastWriteTime -ge $stamp -and $_.Extension -in ('.png','.tsv','.wav') }
if(!$results){Get-Content -LiteralPath $o -Tail 8; throw "Missing run results for $Name"}
Write-Output ("$Name, completed on $(Get-Date -Format 's'), "+$results.Count+" outputs")
$results|Select-Object -Last 4 Name,Length

