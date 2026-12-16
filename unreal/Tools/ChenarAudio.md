# Radio Chenar audio

Run these commands from the Windows Studio directory. The local tools use the studio Python environment, FFmpeg and Node 22. The commands read licensed recordings, the approved player index and the selected synthetic voice takes from Art/Chenar. They need no speech model, live stream or network access.

## Studio masters

~~~powershell
$p=Join-Path $env:LOCALAPPDATA 'Tajrish\Work\venv\Scripts\python.exe'
$project=Split-Path -Parent (Get-Location).Path
$phone=Join-Path $project 'web'
$edit=Join-Path $project 'docs\radio'
& $p Tools\ChenarSongs.py --ids
& $p Tools\ChenarStreet.py
& $p Tools\ChenarProof.py $edit
& $p Tools\ChenarAudition.py --mp3 "$edit\Driving-Audio.mp3"
& $p Tools\ChenarCheck.py --edit "$edit\Radio-Chenar.mp3"
~~~

The first command renders all ten songs and intro stems. Passing track numbers limits the render. The street command renders engine, tire, contact, traffic and weather effects. Passing just the street category also regenerates RoadCall, DriverHorn0 and DriverHorn1 and stages the compact phone rain and horns. The Windows editor's audio import remains a separate step after any master changes.

For only the three revised Windows cues, run the first command below. To preflight without touching Art/Audio, omit the windows flag. The second command copies just the three encoded phone additions into the local build.

~~~powershell
& $p Tools\ChenarDriver.py --windows
& $p Tools\ChenarDriver.py --phone $phone
~~~

DriverHorn0 and DriverHorn1 use two Navab Highway attacks, original diaphragm tones and early reflections. RoadCall is the shorter passing traffic sound. Sprinkle uses an 18-second section of the padded rain file, from 0.28 to 18.28 seconds. The driver script verifies the source hashes and the decoded loop boundary. The phone control calls sound.horn() on the press edge. Its rain normally follows game.rain. A call to sound.sprinkle(level) overrides the audible level from zero to one. Passing null restores automatic tracking.

## Local phone package

The export stages all 56 MP3s and the credit file in _work/Chenar/Portable. The verify option compares every output byte. The publish option updates only the local build directory. Deployment is separate. Fifteen existing clips are preserved from the original Mobile/SecondSun/dist/audio directory when present. Their WAVs provide a fallback if that directory is missing.

For exact comparisons, retain the matching encoders. The current radio and road tracks use FFmpeg N-125875-g5d4d3bdc61. The original FFmpeg on the studio PATH produces the two driver horns and the rain loop. Different versions can encode the same audio with different metadata.

~~~powershell
$radioEncoder=(Get-Command ffmpeg -All | Where-Object { $_.Source -like '*125875*' } | Select-Object -First 1).Source
& $p Tools\ChenarPhoneExport.py --encoder $radioEncoder --verify $phone
& $p Tools\ChenarPhoneCheck.py $phone
node --experimental-default-type=module Tools\ChenarPhoneClock.mjs $phone
~~~

To update the local package after an approved source change, use the export command with --publish in place of --verify. The decoded-file check reads every MP3 and compares the song and voice stems to Windows. The simulated clock covers all 50 current cues. The six remaining files belong to the earlier phone mix. Actual browser autoplay and audio-device testing still require a browser.

## Credits and source records

Art/Chenar/Credits.md feeds the sample folder and Credits.txt through ChenarProof.py. Edition.py packages Credits.txt for Windows. Art/Chenar/PhoneCredits.txt feeds Radio-Chenar-Credits.txt in the phone export. The check reads all three source documents and verifies titles, names, recording links and license links. The alternate bowed take in the source folder was auditioned only.

The approved note ranges live in Art/Chenar/PlayerIndex.json. Running ChenarLab.py produces a separate candidate index under _work/Chenar for comparison. Replacing the approved index changes the underlying performance, so review a new render before using it for a release.
