# Compare graphic variants on an identical fixed route, measuring real frame times.
[CmdletBinding()]
param(
 [Parameter(Mandatory)][string]$Executable,
 [Parameter(Mandatory)][ValidatePattern('^[A-Za-z][A-Za-z0-9]{0,19}$')][string]$Tag,
 [int]$Frames=910,
 [int]$Width=1600,
 [int]$Height=900,
 [ValidateSet('Square','Avenue','Parkway')][string]$Place='Square'
)
$ErrorActionPreference='Stop'
$bin=(Resolve-Path -LiteralPath $Executable).Path
$homeDir=Join-Path $env:LOCALAPPDATA 'Tajrish\Work'
$dir=Join-Path $homeDir 'Northbound'
$py=Join-Path $homeDir 'venv\Scripts\python.exe'
$flags='-TJDemo=open -TJStreetTest -TJCase=cruise -TJQuality=2 -TJLens=1 -TJHUD'
if($Place -eq 'Avenue'){$flags+=' -TJStart=622'}
if($Place -eq 'Parkway'){$flags+=' -TJSurvey -TJParkway'}
$reference=''
$all=@()
# Each mode appears first in at least one pair.
foreach($trial in 'A1','B1','B2','A2','A3','B3'){
 $name=$Tag+$trial
 if(Test-Path -LiteralPath "$dir\$name.timing.tsv"){throw "Use another tag. $name is taken."}
 $cmd=$flags
 if($trial.StartsWith('B')){$cmd+=' -TJHorizon'}
 & "$PSScriptRoot\StreetCheck.ps1" -Name $name -Scene $cmd -Frames $Frames -Render -Width $Width -Height $Height -Executable $bin -Destination $dir
 $hash=(Get-FileHash -LiteralPath "$dir\$name.street.tsv").Hash
 if(!$reference){$reference=$hash}
 if($hash -ne $reference){throw "Vehicle telemetry changed in $name. Inspect before comparing."}
 & $py "$PSScriptRoot\BenchStreet.py" "$dir\$name.timing.tsv"
 if($LASTEXITCODE -ne 0){throw "Timing analysis failed for $name"}
 $stats=Get-Content -LiteralPath "$dir\$name.timing.json" -Raw|ConvertFrom-Json
 $all+=[pscustomobject]@{Trial=$trial;Scene=$Place;FPS=$stats.fps;Median=$stats.median_ms;P95=$stats.p95_ms;P99=$stats.p99_ms;Over50=$stats.over_50ms;Over100=$stats.over_100ms;Draws=$stats.draws.median;Tris=$stats.triangles.median;GPU=$stats.gpu_ms.median;Frames=$stats.frames;Profile=$reference}
 $all|Export-Csv -LiteralPath "$dir\$Tag-horizon.csv" -NoTypeInformation
}
$all | Format-Table Trial,FPS,Median,P95,P99,Over50,Over100,Draws,Tris,GPU
