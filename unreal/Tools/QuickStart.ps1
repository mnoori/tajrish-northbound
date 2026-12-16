[CmdletBinding()]
param([string]$Game,[string]$Project,[switch]$Survey,[switch]$Preview,[switch]$Horizon)
$ErrorActionPreference="Stop"
if(!$Project){$Project=$env:TAJRISH_PLAN}
$Project=(Resolve-Path -LiteralPath $Project).Path
$Game=(Resolve-Path -LiteralPath $Game).Path
$folder=Split-Path -Parent $Game
if ((Split-Path -Leaf $Game) -ne 'Tajrish.exe') {throw 'Point Game at the packaged Tajrish.exe'}
if(!(Test-Path "$folder\Credits\Inventory.sha256")){throw 'Missing credits and file inventory'}
$ws=New-Object -ComObject WScript.Shell
function New-DriveShortcut([string]$Name,[string]$Flags,[string]$Hint){
    $where=Join-Path $Project ($Name+'.lnk')
    $item=$ws.CreateShortcut($where)
    $item.TargetPath=$Game
    $item.WorkingDirectory=$folder
    if($Horizon -and !$Preview){$Flags+=' -TJHorizon'}
    $item.Arguments=($Flags+' -NoSplash -NoAnalytics').Trim()
    $item.Description=$Hint
    $item.IconLocation=$Game+',0'
    $item.Save()
    $check=$ws.CreateShortcut($where)
    if($check.TargetPath -ne $Game -or $check.Arguments -ne $item.Arguments){throw "Bad shortcut $where"}
    Write-Output "$where $($check.Arguments)"
}
if($Preview){
    New-DriveShortcut 'Northbound Preview' '-TJFreeDrive' 'Tajrish Square. Drive south on Valiasr under the plane trees.'
    New-DriveShortcut 'Try the U-turn' '-TJFreeDrive -TJFromTurn' 'Start facing the crossover. Approach at 12 km/h and hold left.'
}else{
    New-DriveShortcut 'Drive Northbound' '-TJFreeDrive' 'Tajrish Square. Drive south on Valiasr under the plane trees.'
    New-DriveShortcut 'Northbound U-turn' '-TJFreeDrive -TJFromTurn' 'Hold A or left by itself to turn. Either pedal gives you manual control.'
    New-DriveShortcut 'Northbound Instrumental' '-TJFreeDrive -TJNoHost' 'Free drive with instrumental Radio Chenar. No spoken station introductions.'
    New-DriveShortcut 'Northbound Menu' '' 'Story, Free Drive, Bazaar and settings.'
    if($Survey){
        New-DriveShortcut 'Parkway to Vanak' '-TJFreeDrive -TJSurvey -TJParkway' 'Drive the extended route study from Parkway.'
        New-DriveShortcut 'Vanak Square' '-TJFreeDrive -TJSurvey -TJVanak' 'Start just before Vanak on the extended route study.'
        New-DriveShortcut 'Tajrish to Vanak' '-TJFreeDrive -TJSurvey' 'Drive the full survey circuit from Tajrish toward Vanak.'
    }
}

