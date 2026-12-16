$ErrorActionPreference='Stop'
Set-Location (Resolve-Path "$PSScriptRoot/../..")
$dist=Join-Path $env:TAJRISH_PLAN 'Mobile/SecondSun/dist'
function New-MobileImage([string]$name,[string]$output,[int]$w,[int]$q){
 & ffmpeg -v error -y -i "Art/$name" -vf "scale=$w`:-2:flags=lanczos" -c:v libwebp -q:v $q "$dist/atlas/$output.webp"
 if($LASTEXITCODE){throw $name}
}
foreach($s in 'Plane','Sayeh','Platanus','Panjere','Shops','ChaharSu','Shishe','Toranj'){
 New-MobileImage "Original/$s.png" $s 768 83
}
New-MobileImage "Original/Petunias.png" "blooms" 640 83
New-MobileImage "Type/TradeSigns.png" 'trade' 1536 91
New-MobileImage "Type/Calligraphy.png" 'type' 1536 89
New-MobileImage 'Scans/Road_D.jpg' 'road' 768 82
New-MobileImage 'Scans/Walk_D.jpg' 'walk' 512 79
foreach($s in 'Low','Rev','Tires','Aftab','Raah','OnScale','CallBell','Paper','Resolve','Proof','DriveBy0','Chenar','Tabestan','Brake','Shift','PickUp','Bump'){
 $rate=if($s -in @('Raah','Aftab','Tabestan')){112}else{72}
 & ffmpeg -y -v error -i "Art/Audio/$s.wav" -ar 44100 -c:a libmp3lame -b:a "$($rate)k" "$dist/audio/$s.mp3"
 if($LASTEXITCODE){throw $s}
}
Get-ChildItem "$dist/atlas" -Filter '*.webp'| Select-Object Name,Length
