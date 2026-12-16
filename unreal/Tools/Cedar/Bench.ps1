# Standalone vehicle QA, with no editor or project build. The production
# drivetrain separately runs Cedar::RunTests through Unreal -TJCedarTest.
param([switch]$Panels)
$ErrorActionPreference = 'Stop'
$studio = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
$source = Join-Path $studio 'Source/Tajrish'
$bench = Join-Path $PSScriptRoot 'Standalone'
$out = Join-Path $studio '_work/Cedar'
$auto = Join-Path $env:LOCALAPPDATA 'Tajrish/Work'
$venv = Join-Path $auto 'venv/Scripts/python.exe'
$vc = Join-Path $auto 'SDK/HostWin64/Win64/VS2022/14.44.35207'
$sdk = 'C:/Program Files (x86)/Windows Kits/10'
$version = '10.0.22621.0'
[void](New-Item -ItemType Directory -Force -Path $out)
$oldInclude = $env:INCLUDE
$oldLibrary = $env:LIB
$oldPath = $env:PATH
Push-Location -LiteralPath $out
try {
    if (Test-Path -LiteralPath $vc) {
        $env:INCLUDE = "$vc/include;$sdk/Include/$version/ucrt;$sdk/Include/$version/shared;$sdk/Include/$version/um"
        $env:LIB = "$vc/lib/x64;$sdk/Lib/$version/um/x64;$sdk/Lib/$version/ucrt/x64"
        $env:PATH = "$vc/bin/Hostx64/x64;$env:PATH"
    }
    $flags = @('/nologo','/O2','/W4','/WX','/EHsc','/std:c++20','/DCEDAR_STANDALONE=1',"/I$bench","/I$source")
    $tests = @("$source/CedarPhysics.cpp","$source/CedarContact.cpp","$source/CedarTests.cpp","$bench/Main.cpp")
    & cl.exe @flags @tests /Fe:CedarBench.exe
    if ($LASTEXITCODE -ne 0) {throw 'Compile failed for CedarBench'}
    & .\CedarBench.exe
    $checks = Import-Csv -LiteralPath 'CedarBench.tsv' -Delimiter ([char]9)
    if ($LASTEXITCODE -ne 0) {
        $checks | Where-Object status -eq 'FAIL' | Format-Table
        throw 'Vehicle bench failed'
    }
    Write-Output "$($checks.Count) standalone vehicle checks passed"
    if ($Panels) {
        & cl.exe @flags /LD "$bench/PanelProbe.cpp" /Fe:PanelProbe.dll
        if ($LASTEXITCODE -ne 0) {throw 'Compile failed for PanelProbe'}
        & $venv -B "$PSScriptRoot/CheckPanels.py"
        if ($LASTEXITCODE -ne 0) {throw 'Panel shader check failed'}
        & $venv -B "$PSScriptRoot/CheckDeformation.py"
        if ($LASTEXITCODE -ne 0) {throw 'Panel displacement check failed'}
        & $venv -B "$PSScriptRoot/CheckContact.py"
        if ($LASTEXITCODE -ne 0) {throw 'Wheel contact and cockpit checks failed'}
        & $venv -B "$PSScriptRoot/CheckHands.py"
        if ($LASTEXITCODE -ne 0) {throw 'Steering grip check failed'}
    }
}
finally {
    $env:PATH = $oldPath
    $env:LIB = $oldLibrary
    $env:INCLUDE = $oldInclude
    Pop-Location
}
