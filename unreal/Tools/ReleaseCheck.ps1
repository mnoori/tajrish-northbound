# Scripted checks of an existing shipping directory. Runs one instance at a time.
# A unique roll is reserved so the dashboard test never changes the player's photos.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Directory,
    [Parameter(Mandatory)][ValidatePattern('^[A-Za-z][A-Za-z0-9]{0,29}$')][string]$Tag,
    [string]$ReportDirectory = "",
    [string[]]$Only = @()
)
$ErrorActionPreference = "Stop"
$work = Join-Path $env:LOCALAPPDATA 'Tajrish\Work'
$folder = (Resolve-Path -LiteralPath $Directory).Path
$exe = Join-Path $folder 'Tajrish.exe'
$python = Join-Path $work 'venv\Scripts\python.exe'
if (-not $ReportDirectory) { $ReportDirectory = $work }
if (-not (Test-Path -LiteralPath $ReportDirectory -PathType Container)) {throw "Missing report directory $ReportDirectory"}
if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) {throw "Missing packaged game $exe"}
if (-not (Test-Path -LiteralPath "$folder\Credits\Inventory.sha256")) {throw 'Run Edition.py on the archive first'}
$env:PYTHONUTF8 = '1'
$env:TAJRISH_PLAN = $ReportDirectory
$roll = Get-Random -Minimum 300000 -Maximum 8999999
$tests = @(
    @{ Key = 'Crossings'; Width = 1536; Height = 864; Args = '-nosound -NullRHI -TJDemo=open -TJPaths -TJLiveWalk -TJFrames=29000' }
    @{ Key = 'Greengrocer'; Width = 1536; Height = 864; Args = '-nosound -NullRHI -TJDemo=open -TJWeigh -TJFrames=1775 -UseFixedTimeStep -FPS=30 "-TJDt=0.03333333333"' }
    @{ Key = 'Summer'; Width = 1760; Height = 990; Args = '-TJDemo=open -TJWeigh -TJMix -AudioMixer -Deterministic -DeterministicAudio -TJFrames=691 -TJHUD -TJFrom=141 -TJEvery=17 -UseFixedTimeStep -FPS=30 "-TJDt=0.03333333333" -TJTiming' }
    @{ Key = 'Rivers'; Width = 1536; Height = 864; Args = '-nosound -NullRHI -TJDemo=open -TJTerraces -TJFieldTime=4370 -TJFrames=90000' }
    @{ Key = 'Terrace'; Width = 1760; Height = 990; Args = '-TJDemo=open -TJBook=GardenTea -TJMix -AudioMixer -Deterministic -DeterministicAudio -TJHour=1 -TJFrames=581 -TJFrom=60 -TJEvery=79 -UseFixedTimeStep "-TJDt=0.03333333333" -FPS=30 -TJTiming' }
    @{ Key = 'Reading'; Width = 1920; Height = 1080; Args = '-nosound -TJDemo=open -TJFolio -TJHUD -TJTiming -TJFrames=874 -TJFrom=109 -TJEvery=13 -UseFixedTimeStep -FPS=30 "-TJDt=0.03333333333" ' }
    @{ Key = 'Niki'; Width = 1760; Height = 990; Args = '-nosound -TJDemo=open -TJTalk -TJOrigin=12 -TJModel=5 -TJAt=66 -TJHUD -TJMemory -TJTiming -TJFrom=111 -TJEvery=42 -TJFrames=455 -UseFixedTimeStep -FPS=30 "-TJDt=0.03333333333" -TJFa' }
    @{ Key = 'Story'; Width = 1920; Height = 1080; Args = '-nosound -TJDemo=a -TJHUD -TJTiming -TJFrames=843 -TJFrom=35 -TJEvery=27 -TJReady=132 -UseFixedTimeStep -FPS=30 "-TJDt=0.03333333333"' }
    @{ Key = '00'; Width = 1600; Height = 900; Args = '-TJDemo=open -TJShuttle -TJBusViews -TJTiming -TJFrom=73 -TJEvery=42 -TJFrames=704 -UseFixedTimeStep -FPS=30 "-TJDt=0.033333333333" -TJHUD  -Deterministic -DeterministicAudio -AudioMixer -TJMix' }
    @{ Key = 'All'; Width = 1536; Height = 864; Args = '-nosound -TJLogic -NullRHI -TJMiss -TJRuns=26 -TJDemo=a -TJNoMirror -TJFrames=1000000' }
    @{ Key = 'Map'; Width = 1600; Height = 1000; Args = '-nosound -TJDemo=menu -TJMapTest -TJAt=55 -TJStay=72 -TJHUD -TJFlip -TJTiming -TJFrom=82 -TJEvery=45 -TJFrames=1131 -UseFixedTimeStep -FPS=30 "-TJDt=0.03333333333"' }
    @{ Key = 'Go'; Width = 1536; Height = 864; Args = '-nosound -TJDemo=open -TJShuttle -NullRHI -TJNoMirror -TJFast -TJFrames=13000 "-TJDt=0.0833333333" -TJCoachPad' }
    @{ Key = 'Stamp'; Width = 1536; Height = 864; Args = '-nosound -TJDemo=open -TJTyres -NullRHI -TJFrames=100000 -TJNoMirror' }
    @{ Key = 'Treads'; Width = 1440; Height = 810; Args = '-nosound -NullRHI -TJDemo=open -TJStart=153 -TJYalda -TJScanBike -TJFrames=10000' }
    @{ Key = 'Scooter'; Width = 1920; Height = 1080; Args = '-TJDemo=open -TJStart=153 -TJYalda -TJBikeStory -TJHUD -TJTiming -TJFrom=92 -TJEvery=23 -TJFrames=633 -FPS=30 -UseFixedTimeStep -TJDt=0.03333333333 -Deterministic -DeterministicAudio -AudioMixer -TJMix' }
    @{ Key = 'Vehicle'; Width = 1680; Height = 1050; Args = '-nosound -TJDemo=menu -TJMapTest -TJMapBike -TJStop=5 -TJAt=45 -TJStay=88 -TJHUD -TJFlip -TJTiming -TJFrom=58 -TJEvery=10 -TJFrames=251 -UseFixedTimeStep -FPS=30 -TJDt=0.03333333333' }
    @{ Key = 'Pin'; Width = 1664; Height = 936; Args = '-nosound -TJDemo=open -TJPostcard -TJRoll=__SESSION__ -TJHUD -TJTiming -TJFrom=82 -TJEvery=20 -TJFrames=386 -UseFixedTimeStep -FPS=30 -TJDt=0.03333333333 -TJFa' }
    @{ Key = 'Restore'; Width = 1600; Height = 1000; Args = '-nosound -TJDemo=open -TJStart=3 -TJLens=0 -TJPostFull -TJRoll=__SESSION__ -TJHUD -TJTiming -TJFrom=116 -TJEvery=40 -TJFrames=209 -UseFixedTimeStep -FPS=30 -TJDt=0.03333333333 -TJHands -TJHandYaw=34 -TJHandLens=42 -TJHandPitch=-17' }
    @{ Key = 'Sky'; Width = 1920; Height = 1080; Args = '-TJDemo=open -TJStormTest -TJTiming -TJHUD -TJFrames=878 -TJFrom=92 -TJEvery=17 -FPS=30 -UseFixedTimeStep -TJDt=0.03333333333 -Deterministic -DeterministicAudio -AudioMixer -TJMix' }
    @{ Key = 'Shopper'; Width = 1504; Height = 846; Args = '-nosound -TJDemo=open -TJTalk -TJOrigin=3 -TJModel=3 -TJAt=66 -TJHUD -TJMemory -TJTiming -TJFrom=111 -TJEvery=42 -TJFrames=455 -UseFixedTimeStep -FPS=30 "-TJDt=0.03333333333" -TJFa' }
    @{ Key = 'TheChef'; Width = 1504; Height = 846; Args = '-nosound -TJDemo=open -TJTalk -TJOrigin=9 -TJModel=0 -TJAt=66 -TJHUD -TJMemory -TJTiming -TJFrom=111 -TJEvery=42 -TJFrames=455 -UseFixedTimeStep -FPS=30 "-TJDt=0.03333333333" -TJGuest' }
    @{ Key = 'Gardener'; Width = 1504; Height = 846; Args = '-nosound -TJDemo=open -TJTalk -TJOrigin=7 -TJModel=6 -TJAt=66 -TJHUD -TJMemory -TJTiming -TJFrom=111 -TJEvery=42 -TJFrames=455 -UseFixedTimeStep -FPS=30 "-TJDt=0.03333333333" -TJPad' }
)
$keys = ($tests | ForEach-Object { $_.Key })
foreach ($item in $Only) { if ($item -notin $keys){throw "Unknown test $item"} }
foreach ($case in $tests) {
    if ($Only.Count -and $case.Key -notin $Only) { continue }
    $name = $Tag + $case.Key
    if (Get-ChildItem -LiteralPath $work -File -Filter "$name.*" | Select-Object -First 1) {
        throw "There are earlier results with the name $name. Supply an unused tag."
    }
    $flags = $case.Args.Replace('__SESSION__', [string]$roll)
    $launch = '-RenderOffscreen -WINDOWED -ForceRes -unattended -nop4 -nosplash -NoAnalytics -ResX=' + $case.Width + ' -ResY=' + $case.Height + ' -TJShot=' + $name + ' -TJOut="' + $work + '" ' + $flags
    if($case.Key -eq 'Restore' -and (!$Only.Count -or 'Pin' -in $Only)){
        # Travelling via the map resets the chase camera. Reload in the cabin directly.
        $album=Join-Path $work "PrintTest\$roll"
        $photo=(Get-Content -LiteralPath "$album\OnTheDash.txt" -Raw).Trim()
        if($photo -notmatch '^Tehran-[0-9-]+\.png$' -or !(Test-Path -LiteralPath (Join-Path $album $photo) -PathType Leaf)){throw "Missing dashboard print for $Tag"}
    }
    Write-Output $name
    $process = Start-Process -WindowStyle Hidden -FilePath $exe -WorkingDirectory $folder -ArgumentList $launch -PassThru -Wait
    if ($process.ExitCode -ne 0){throw "$name exited $($process.ExitCode)"}
    if (-not (Get-ChildItem -LiteralPath $work -File -Filter "$name.*" | Select-Object -First 1)) {throw "No output from $name"}
}
if ($Only.Count -eq 0) {
    & $python "$PSScriptRoot\Audit.py" $folder $Tag "$ReportDirectory\$Tag.md"
    if ($LASTEXITCODE -ne 0) {throw 'The audit failed. See the test counters.'}
}
