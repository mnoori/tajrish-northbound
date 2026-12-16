# Drive production controls through real keyboard inputs and read the wheel contact probes.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z][A-Za-z0-9]{0,23}$')][string]$Tag,
    [string]$Executable="",
    [string]$Destination="",
    [string[]]$Cases,
    [switch]$Screens
)
$ErrorActionPreference='Stop'
if(!$Destination){$Destination=Join-Path $env:LOCALAPPDATA 'Tajrish\Work\Northbound'}
$known = @('Dynamics','Turn','Turn60','Turn120','F2','Practice','Practice60','Practice120','PracticeWet','PracticeWet60','PracticeWet120','PracticeSurvey','PracticeSurveyWet','Impact','Grazing','Reverse','Stopped','City','Loop','Radio','Parkway','Vanak','Survey')
if (-not $PSBoundParameters.ContainsKey('Cases')) { $Cases = $known }
if ($Cases.Count -lt 1) {throw 'Choose at least one test.'}
foreach ($case in $Cases) {
    if ($case -notin $known) {throw "Unknown street test $case"}
}
if (@($Cases | Sort-Object -Unique).Count -ne $Cases.Count) {throw 'Choose each test once.'}
if((Test-Path -LiteralPath $Destination) -and (Get-ChildItem -LiteralPath $Destination -File -Filter "$Tag*.street.tsv" | Select-Object -First 1)){
    throw "Tag $Tag already has street data. Use a new tag so old results cannot enter this report."
}
$results=@()
function Invoke-StreetTrial([string]$Kind,[string]$Keys,[int]$Seconds,[int]$hz=30){
    if ($Kind -notin $Cases) { return }
    $name=$Tag+$Kind
    $test="-TJDemo=open -TJStreetTest -TJLens=1 $Keys"
    $snap=$Screens.IsPresent -and ($Kind -in @("Impact","F2","Grazing","City","Reverse"))
    if($snap){$test+=' -TJHUD -TJEvery=25 -TJFrom=12'}
    # FPassingRain drives the water film through a rendering component.
    # NullRHI would silently give dry tyres, even with -TJRain.
    if($Keys.Contains('-TJRain')){
        $snap=$true
        $test+=' -TJQuality=1 -TJHUD -TJEvery='+($hz*4)+' -TJFrom='+($hz*5)
    }
    $step=(1.0/$hz).ToString('R',[Globalization.CultureInfo]::InvariantCulture)
    $width=if($Keys.Contains('-TJRain')){960}else{1600}
    & "$PSScriptRoot\StreetCheck.ps1" -Name $name -Scene $test -Executable $Executable -Destination $Destination -Frames ($hz*$Seconds) -Step $step -Width $width -Height ($width*9/16) -Render:$snap
}
Invoke-StreetTrial Dynamics '-TJCedarTest' 2
$turn='-TJCase=turn -TJStart=715 -TJD=-2.82 -TJV=3.34'
Invoke-StreetTrial Turn $turn 11
Invoke-StreetTrial Turn60 $turn 11 60
Invoke-StreetTrial Turn120 $turn 11 120
Invoke-StreetTrial F2 '-TJCase=turn -TJFromTurn' 16
$lesson='-TJCase=practice -TJFromTurn -TJDelay=3'
Invoke-StreetTrial Practice $lesson 20
Invoke-StreetTrial Practice60 $lesson 20 60
Invoke-StreetTrial Practice120 $lesson 20 120
Invoke-StreetTrial PracticeWet "$lesson -TJRain" 20
Invoke-StreetTrial PracticeWet60 "$lesson -TJRain" 20 60
Invoke-StreetTrial PracticeWet120 "$lesson -TJRain" 20 120
Invoke-StreetTrial PracticeSurvey "$lesson -TJSurvey" 20
Invoke-StreetTrial PracticeSurveyWet "$lesson -TJSurvey -TJRain" 20
Invoke-StreetTrial Impact '-TJCase=impact -TJStart=53 -TJD=3.37 -TJV=12.81' 9
Invoke-StreetTrial Grazing '-TJCase=impact -TJStart=14 -TJD=3.38 -TJV=9.32' 9
Invoke-StreetTrial Reverse '-TJCase=reverse -TJStart=90' 6
Invoke-StreetTrial Stopped '-TJCase=idle -TJStart=53' 14
Invoke-StreetTrial City '-TJCase=show' 16
Invoke-StreetTrial Loop '-TJCase=cruise' 360
Invoke-StreetTrial Radio '-TJCase=tune' 10
Invoke-StreetTrial Parkway '-TJCase=cruise -TJSurvey -TJParkway' 100
Invoke-StreetTrial Vanak '-TJCase=cruise -TJSurvey -TJVanak' 100
Invoke-StreetTrial Survey '-TJCase=cruise -TJSurvey' 1390
$py=Join-Path $env:LOCALAPPDATA 'Tajrish\Work\venv\Scripts\python.exe'
& $py "$PSScriptRoot\StreetStats.py" $Destination $Tag
if($LASTEXITCODE -ne 0){throw "A driving trial needs attention. See $Destination\$Tag-report.csv"}
$actual = @(Import-Csv -LiteralPath "$Destination\$Tag-report.csv" | ForEach-Object { $_.trial })
if($actual.Count -ne $Cases.Count -or (Compare-Object $Cases $actual)){throw "Unexpected trial coverage for $Tag"}
