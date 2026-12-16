# Record a set of clean in-engine takes with their own street ambience.
# Use an isolated profile so the final edit can have one continuous station.
[CmdletBinding()]
param([Parameter(Mandatory)][string]$Executable, [string[]]$Only=@(), [int]$Width=1600)
$ErrorActionPreference='Stop'
if($Width -notin @(1280,1600,1920)){throw 'Unknown format'}
$height=[int]($Width*9/16)
$work=Join-Path $env:LOCALAPPDATA 'Tajrish\Work'
$repo=Join-Path $work 'Reels'
$presets=[ordered]@{
    Meydan='-TJStart=2 -TJV=7 -TJLens=1 -TJHour=0'
    Rain='-TJStart=354 -TJV=11 -TJLens=0 -TJHour=0 -TJRain'
    Parkway='-TJSurvey -TJStart=2287 -TJV=10 -TJLens=2 -TJHour=0'
    Vanak='-TJSurvey -TJStart=6855 -TJV=10 -TJLens=1 -TJHour=1'
    Return='-TJSurvey -TJStart=13090 -TJV=10 -TJLens=1 -TJHour=1'
}
foreach($label in $presets.Keys){
    if($Only.Count -and $label -notin $Only){continue}
    $name='City-'+$label
    $first=43
    $last=295
    $dir=Join-Path $repo $name
    $file=Join-Path $repo ($name+'.mp4')
    if((Test-Path -LiteralPath $dir) -or (Test-Path -LiteralPath $file)){throw "This take already exists $name"}
    Write-Output "Recording $name"
    $scene="-TJDemo=open -TJStreetTest -TJCase=cruise -TJQuality=2 "+$presets[$label]
    & "$PSScriptRoot\Film.ps1" -Name $name -Scene $scene -At $repo -Executable $Executable -Width $width -Height $height -First $first -Last $last -StreetOnly
    if(!$?){throw "Recording failed $name"}
    $frames=& ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of default=nk=1:nw=1 $file
    if($LASTEXITCODE -or [int]$frames -ne ($last-$first)){throw "Missing frames $name"}
    $timing=Import-Csv -LiteralPath "$dir\$name.street.tsv" -Delimiter ([char]9)
    $hits=$timing|Where-Object { [int]$_.impacts -gt 0 -or [int]$_.WAE -gt 0 -or [int]$_.tune -ge 0 }
    if($hits -or $timing.Count -lt 289){throw "Review impact, radio or contact in $name"}
    if(!(Select-String -LiteralPath "$dir\$name.mix.txt" -SimpleMatch 'Clipped samples 0' -Quiet)){throw "Clipped $name"}
    $mp4=Get-Item -LiteralPath $file
    $digest=(Get-FileHash -LiteralPath $mp4.FullName).Hash
    # Discard only the temporary frame sequence from this new, verified take.
    $target=(Resolve-Path -LiteralPath $dir).Path
    $expected=(Join-Path $env:LOCALAPPDATA ("Tajrish\Work\Reels\"+$name))
    if($target -ne $expected -or (Get-Item -LiteralPath $target).LinkType){throw 'Unexpected capture path'}
    $pngs=@(Get-ChildItem -LiteralPath $target -File | Where-Object {$_.Name -match ('^'+$name+'_f[0-9]{6}\.png$')})
    if($pngs.Count -ne [int]$frames -or $mp4.Length -lt 800000){throw "Review master $name"}
    foreach($p in $pngs){
        if($p.DirectoryName -ne $target -or $p.LinkType){throw "Unexpected frame $p"}
        Remove-Item -LiteralPath $p.FullName
    }
    Write-Output "Recorded $name, $frames frames, $digest"
}
