# Tajrish for Unreal Engine 5.9

[Back to the game](../README.md) · [Original credits](Credits/Credits.txt) · [Conversation cue sheet](Voice/Cue%20sheet.csv) · [Road study](Tools/Corridor/README.md)

The [project](Tajrish.uproject) uses two C++ modules. Tajrish builds and simulates the street at runtime. StrandMotion handles optional hair animation. The default map is the engine's Entry map. Start Play to create the city. The browser game at the repository root runs independently of these modules.

## What is in Git

- `Source/`, `Shaders/`, `Config/`, `Tajrish.uproject` and the authored tables in `Content/Drive/`.
- Build and asset generation code in `Tools/`. The files under `_work/` preserve selected authoring scripts. CornerArt, VanakArt and Wedge are already incorporated in the shipped road plans. Appending their plans again would duplicate geometry.
- Map extracts and data notices, the original font licenses, recording attributions, sample measurements and all 211 voice cues.

The Git tree excludes the multi-gigabyte Unreal content library, Epic source assets, character authoring files, editor binaries and caches. An existing Northbound owner can use the original local content library with this source. The browser game and the C++ vehicle bench work without it. The raw studio capture library and some intermediate inputs for historical art scripts stay outside this repository.

## Existing owner build

With the same project owner's original files and applicable licenses, copy the original Studio project's `Content/Tehran` directory intact to `unreal/Content/Tehran`. Preserve the checked-in `Content/Drive` directory. Editing the C++ game or the drive tables does not require rebaking imported graphics.

Install Unreal Engine 5.9 and its Windows C++ toolchain. In PowerShell, from this directory, set `TAJRISH_ENGINE` to the engine installation if it is outside the default location. The example assumes the usual Epic Games folder.

~~~powershell
$env:TAJRISH_ENGINE = 'C:\Program Files\Epic Games\UE_5.9'
.\Tools\Build.ps1 Editor
& "$env:TAJRISH_ENGINE\Engine\Binaries\Win64\UnrealEditor.exe" "$PWD\Tajrish.uproject" -game -TJFreeDrive -TJSurvey -TJParkway
~~~

Leave out `-TJParkway` to start in Tajrish. Leave out `-TJSurvey` for the local district. Launch without the gameplay flags for the story menu. In Free drive, **B** toggles cruise, **C** changes camera, **U** toggles rain, **N** toggles the radio, **F2** starts the U-turn lesson and **R** recovers the car. Stop and press **E** to get out.

## Vehicle development without an editor

In a Visual Studio x64 developer PowerShell, run `.\Tools\Cedar\Bench.ps1` here. The standalone C++ tests use the same body and contact code with an isolated drivetrain curve. The production drivetrain uses ChaosVehiclesCore. The [Windows dynamics measurements](../docs/measurements/FinalDynamics.cedar.tsv) came from the packaged game.

All road positions are in metres in the authoring tools, with X pointing north and Y east. Convert to Unreal centimetres at the engine boundary. The 120 Hz vehicle simulation, the road surface, the street plans and the camera all share those coordinates.
