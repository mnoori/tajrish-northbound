# Isolated MSVC probe. Does not run Unreal or change any runtime file.
param([switch]$Signals,[switch]$QueueTest)
$ErrorActionPreference='Stop'
$tools=Join-Path $env:LOCALAPPDATA 'Tajrish/Work'
$python=Join-Path $tools 'venv/Scripts/python.exe'
$vc=Join-Path $tools 'SDK/HostWin64/Win64/VS2022/14.44.35207'
$sdk='C:/Program Files (x86)/Windows Kits/10'
$version='10.0.22621.0'
$oldInclude=$env:INCLUDE
$oldLibrary=$env:LIB
$oldPath=$env:PATH
Push-Location -LiteralPath $PSScriptRoot
try {
    if (Test-Path -LiteralPath $vc) {
        $env:INCLUDE="$vc/include;$sdk/Include/$version/ucrt;$sdk/Include/$version/shared;$sdk/Include/$version/um"
        $env:LIB="$vc/lib/x64;$sdk/Lib/$version/um/x64;$sdk/Lib/$version/ucrt/x64"
        $env:PATH="$vc/bin/Hostx64/x64;$env:PATH"
    }
    if ($Signals) { & $python -B Extract.py --signal }
    else { & $python -B Extract.py }
    if ($LASTEXITCODE -ne 0) {throw 'Could not extract current traffic procedures.'}
    if ($Signals) {
        & cl.exe /nologo /EHsc /O2 /std:c++20 /W3 /utf-8 /DCEDAR_STANDALONE /I. /I../../Source/Tajrish Signal.cpp ../../Source/Tajrish/CedarContact.cpp ../../Source/Tajrish/CedarPhysics.cpp /Fe:Signal.exe
    } else { & cl.exe /nologo /EHsc /O2 /std:c++20 /W3 /utf-8 Probe.cpp /Fe:Probe.exe }
    if ($LASTEXITCODE -ne 0) {throw 'Could not compile standalone traffic probe.'}
    if ($Signals -and $QueueTest) {
        & .\Signal.exe 27 brief | Tee-Object -FilePath queue.txt
        $source=Get-Content -LiteralPath Signal.cpp -Raw -Encoding UTF8
        $source.Replace('if(Street.Initialized&&A.Speed<8.6){','if(Street.Initialized&&A.Speed<8.6&&(!Road.Survey||FParkwaySignals::Approach(A.S)<0)){') | Set-Content -LiteralPath Candidate.cpp -Encoding utf8
        & cl.exe /nologo /EHsc /O2 /std:c++20 /W3 /utf-8 /DCEDAR_STANDALONE /I. /I../../Source/Tajrish Candidate.cpp CedarContact.obj CedarPhysics.obj /Fe:Candidate.exe
        if ($LASTEXITCODE -ne 0) {throw 'Standalone queue candidate failed to compile.'}
        & .\Candidate.exe 27 brief | Tee-Object -FilePath candidate.txt
    }
    elseif ($Signals) { & .\Signal.exe | Tee-Object -FilePath signals.txt }
    else { & .\Probe.exe | Tee-Object -FilePath results.txt }
    if ($LASTEXITCODE -ne 0) {throw 'Traffic probe failed.'}
} finally {
    $env:INCLUDE=$oldInclude
    $env:LIB=$oldLibrary
    $env:PATH=$oldPath
    Pop-Location
}
