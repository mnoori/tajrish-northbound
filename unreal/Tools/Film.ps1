# Record the Windows game running its deterministic player. Keep visual and audio clocks locked.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[A-Za-z0-9-]{1,40}$')][string]$Name,
    [string]$Executable,
    [string]$At,
    [string]$Scene='-TJDemo=a -TJReady=168 -TJHUD',
    [int]$First=1,
    [int]$Last=1441,
    [int]$Width=1920,
    [int]$Height=1080,
    [switch]$StreetOnly
)
$ErrorActionPreference='Stop'
if(-not $At){$At=Join-Path $env:LOCALAPPDATA 'Tajrish\Work\Reels'}
if(-not $Executable){$Executable=Join-Path (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)) 'Second Sun\Windows\Tajrish.exe'}
$app=(Get-Item -LiteralPath $Executable -ErrorAction Stop).FullName
$path=Join-Path $At $Name
if(Test-Path -LiteralPath $path){throw "A take already exists at $path"}
$null=New-Item -Path $path -ItemType Directory -Force
if($StreetOnly){
    # An isolated test profile leaves the driver's saved radio untouched.
    @("Music=0","Radio=0","Effects=0.88","Voice=1","Quality=2")|Set-Content -LiteralPath "$path\test-profile.ini" -Encoding ascii
    $Scene+=" -TJProfile"
}
$First=[Math]::Max(1,$First)
if($Width -lt 640 -or $Height -lt 360 -or $First -ge $Last){throw 'Bad frame range or size'}
$byteBudget=([int64]$Last-$First+2)*$Width*$Height*4
$disk=Get-PSDrive -Name (Get-Item -LiteralPath $path).PSDrive.Name
if($disk.Free -lt (8GB+$byteBudget)){throw 'Insufficient free space for a full take'}
$argsToGame="-RenderOffscreen -WINDOWED -ForceRes -ResX=$Width -ResY=$Height -unattended -nop4 -nosplash -NoAnalytics -TJShot=$Name -TJOut=`"$path`" $Scene -TJTiming -AudioMixer -TJMix -DeterministicAudio -Deterministic -UseFixedTimeStep -FPS=30 -TJDt=0.0333333333333333 -TJFrames=$Last -TJFrom=$First -TJEvery=1 -TJMixStart=$First"
$desc=[ordered]@{app=$app; arguments=$argsToGame; first=$First; stop=$Last; resolution=@($Width,$Height); fps=30; startUtc=[DateTime]::UtcNow}
$desc | ConvertTo-Json | Set-Content -LiteralPath "$path\take.json" -Encoding utf8
$proc=Start-Process -FilePath $app -WorkingDirectory (Split-Path -Parent $app) -ArgumentList $argsToGame -WindowStyle Hidden -Wait -PassThru
if($proc.ExitCode -ne 0){throw "Shot failed with code $($proc.ExitCode)"}
$wave=Join-Path $path ($Name+'.wav')
if(-not(Test-Path -LiteralPath $wave)){throw 'No synchronized mix'}
$made=(Get-ChildItem -LiteralPath $path -Filter ($Name+'_f*.png') | Sort-Object Name)
if($made.Count -lt 1){throw 'No frames'}
$actual=[int]$made[-1].BaseName.Substring($Name.Length+2)
if($made.Count -ne ($actual-$First+1)){throw ('Non-consecutive take. Review '+$path)}
$desc['endUtc']=[DateTime]::UtcNow
$desc['lastWritten']=$actual
$desc['fileCount']=$made.Count
$desc | ConvertTo-Json | Set-Content -LiteralPath "$path\take.json" -Encoding utf8
Get-Content -LiteralPath "$path\$Name.mix.txt"
$master=Join-Path $At ($Name+'.mp4')
$duration=($made.Count/30.0).ToString('0.000000',[Globalization.CultureInfo]::InvariantCulture)
# Gold master for local screening. No enhancement, HUD reconstruction or frame interpolation.
& ffmpeg -nostdin -hide_banner -loglevel warning -y -framerate 30 -start_number $First -i "$path\${Name}_f%06d.png" -i $wave -map 0:v:0 -map 1:a:0 -vf 'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1' -t $duration -c:v libx264 -threads 7 -preset veryfast -crf 15 -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart $master
if($LASTEXITCODE -ne 0){throw "Encoder failed $master"}
& ffprobe -v error -show_entries stream=codec_name,nb_frames,width,height,sample_rate,channels,duration,avg_frame_rate -of json $master
if($LASTEXITCODE -ne 0){throw "Probe failed $master"}
Write-Output "Mastered $master"
