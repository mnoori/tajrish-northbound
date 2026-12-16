param(
    [Parameter(Mandatory=$true)][string]$Game,
    [Parameter(Mandatory=$true)][string]$Link,
    [switch]$Install
)
$ErrorActionPreference='Stop'
$gameFile=(Get-Item -LiteralPath $Game).FullName
$windows=Split-Path -Parent $gameFile
if((Split-Path -Leaf $gameFile) -ne 'Tajrish.exe' -or !(Test-Path -LiteralPath "$windows/Credits/Inventory.sha256")){throw 'Choose an edition of Second Sun with an inventory.'}
$homeDir=Split-Path -Parent $windows
$player=Join-Path $homeDir 'Browser'
$node=(Get-Command node.exe -CommandType Application | Select-Object -First 1).Source
$ps=(Get-Command powershell.exe -CommandType Application | Select-Object -First 1).Source
if((& $node -p "Number(process.versions.node.split('.')[0])") -lt 18){throw "Node.js 18 or later is required for the local browser bridge."}
New-Item -Type Directory -Path $player -Force|Out-Null
foreach($leaf in 'play.html','play.js','sun.svg','serve.cjs','cover.png','En.ttf','Fa.ttf','manrope-OFL.txt','vazirmatn-OFL.txt','package-lock.json','package.json'){
    Copy-Item -LiteralPath "$PSScriptRoot/Window/$leaf" -Destination "$player/$leaf" -Force
}
foreach($k in 'serve.cjs','play.js'){
    & $node --check "$player/$k"
    if($LASTEXITCODE){throw "Failed to parse $k"}
}
if(!(Test-Path -LiteralPath "$player/node_modules/ws/LICENSE")){
    if(!$Install){throw 'Missing local browser dependency. Re-run with -Install on the build machine.'}
    Push-Location -LiteralPath $player
    try{
        & npm.cmd ci --ignore-scripts --no-fund --no-audit --omit=dev --prefer-offline
        if($LASTEXITCODE){throw 'Could not install the locked browser dependency'}
    }finally{Pop-Location}
}
$pkg=Get-Content -LiteralPath "$player/node_modules/ws/package.json" -Raw|ConvertFrom-Json
if($pkg.version -ne '8.23.2' -or $pkg.license -ne 'MIT'){throw 'Check the WebSocket runtime'}
$runtime=Join-Path $player 'serve.cjs'
foreach($x in @($node,$gameFile,$runtime)){if($x.Contains("'") -or $x.Contains('"')){throw 'Use a path without quotation marks.'}}
$command="& '$node' '$runtime' '$gameFile'"
$wsh=New-Object -ComObject WScript.Shell
$lnk=$wsh.CreateShortcut($Link)
$lnk.TargetPath=$ps
$lnk.Arguments='-NoLogo -NoProfile -NonInteractive -WindowStyle Hidden -Command "'+$command+'"'
$lnk.WorkingDirectory=$player
$lnk.WindowStyle=7
$lnk.IconLocation=$gameFile+',0'
$lnk.Description='Tajrish • Second Sun in the default browser on this PC'
$lnk.Save()
$read=$wsh.CreateShortcut($Link)
if(!$read.Arguments.Contains($runtime) -or !$read.Arguments.Contains($gameFile)){throw 'Bad local player shortcut'}
$manifest=foreach($f in (Get-ChildItem -LiteralPath $player -File -Recurse|Sort-Object FullName)){
    if($f.Name -eq 'Inventory.sha256'){continue}
    (Get-FileHash -LiteralPath $f.FullName).Hash.ToLower()+'  '+$f.FullName.Substring($player.Length+1)
}
[IO.File]::WriteAllLines("$player/Inventory.sha256",[string[]]$manifest,[Text.UTF8Encoding]::new($false))
Write-Output "Browser shortcut at $Link"
Write-Output "$($manifest.Count) files plus Node.js from $node"
