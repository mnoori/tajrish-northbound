# Tajrish for Unreal Engine 5.9

[Back to the game](../README.md) · [Original credits](Credits/Credits.txt) · [Conversation cue sheet](Voice/Cue%20sheet.csv) · [Road study](Tools/Corridor/README.md)

The [project](Tajrish.uproject) uses two C++ modules. Tajrish builds and simulates the street at runtime. StrandMotion handles optional hair animation. The default map is the engine's Entry map. Start Play to create the city. The browser game at the repository root runs independently of these modules.

## What is in Git

- `Source/`, `Shaders/`, `Config/`, `Tajrish.uproject` and the authored tables in `Content/Drive/`.
- Build and asset generation code in `Tools/`. The files under `_work/` preserve selected authoring scripts. CornerArt, VanakArt and Wedge are already incorporated in the shipped road plans. Appending their plans again would duplicate geometry.
- Map extracts and data notices, the original font licenses, recording attributions, sample measurements and all 211 voice cues.

## Restore the optional Unreal content

The [v0.2.0 release](https://github.com/mnoori/tajrish-northbound/releases/tag/v0.2.0) adds the city, street objects, vehicles, public cast, materials, sound and Radio Chenar as **1,883 editable assets**. Run these commands from the **repository root** with Python 3.10 or later. The Windows launcher also accepts `py -3` in place of `python`. No Python packages are needed for restoration.

~~~sh
python unreal/restore.py
python unreal/restore.py --verify
~~~

The 13 runtime archives total about 1.02 GB and install to `unreal/Content/Tehran/` (1.10 GB). The installer checks [SHA-256 hashes and sizes](ContentPacks.json) before accepting any archive or file. It skips matching content, refuses to overwrite edits and fetches only packs with missing files. Run the same command to resume. For a machine with restricted network access, copy the ZIPs from the release and use `python unreal/restore.py --from-dir path/to/zips`. Use `--verify` for a read-only check. Run `python tools/test_restore.py` for the offline installer tests.

The release uses original portrait artwork, custom clothing, and CC0 MakeHuman figures. The public figures have built-in hair geometry. Facial motion and the poses of seated passengers, drivers and shop staff differ from the Windows reference captures. The editor can load the supplied characters without a MetaHuman sign-in. See [distribution notes](../NOTICE.md) for details.

Restored files are ignored by Git. Commit gameplay changes, source art recipes and drive tables normally. Keep modified binary assets backed up separately. Use a fresh checkout to try a different set of assets.

## Build and drive on Windows

Install Unreal Engine 5.9 and its Windows C++ toolchain. The engine, editor modules, hardware-specific shader caches and cooked build are separate from the repository. Allow extra space for compilation and the Unreal cache. From the repository root in PowerShell, change into `unreal` and set the engine location to match your installation.

~~~powershell
cd unreal
$env:TAJRISH_ENGINE = 'C:\Program Files\Epic Games\UE_5.9'
.\Tools\Build.ps1 Editor
& "$env:TAJRISH_ENGINE\Engine\Binaries\Win64\UnrealEditor.exe" "$PWD\Tajrish.uproject" -game -TJFreeDrive -TJSurvey -TJParkway
~~~

For a smaller Windows build, use `.\Tools\Build.ps1 Editor -LowDisk` in place of the build command above. This skips precompiled headers and debug symbols, so the first compile takes longer and debugging is limited. Use a regular build to restore symbols. Both paths still need the engine and C++ SDK.

Leave out `-TJParkway` to start in Tajrish. Leave out `-TJSurvey` for the local district. Launch without the gameplay flags for the story menu. In Free drive, **B** toggles cruise, **C** changes camera, **U** toggles rain, **N** toggles the radio, **F2** starts the U-turn lesson and **R** recovers the car. Stop and press **E** to get out.

## Character development

Skip this section to play. To edit the public bodies, work in a **separate public checkout** with the editor module built. The regeneration process replaces 34 character meshes. Keep backups of any custom meshes. From `unreal/`, use a Python 3.11 virtual environment and run the following in PowerShell with the editor closed.

~~~powershell
python restore.py --cast-source
python -m pip install -r Tools/requirements-cast.txt
python Tools/CommunityCast.py
.\Tools\Editor.ps1 CommunityBake
~~~

The extra 79 MB archive provides 122 [CC0 body, garment and rig inputs](Art/Cast/credits.json). [CommunityCast.py](Tools/CommunityCast.py) writes intermediate meshes to `_work/Community`. [CommunityBake.py](Tools/CommunityBake.py) imports them through the project's street mesh builder. The public surface detail at `T_PerformerSkinMicro3_N` is a renamed copy of `T_Leather_N` from [Rob Tuytel's CC0 texture](https://polyhaven.com/a/leather_white). It occupies the material slot used for fine grain.

**Original studio edition.** To reproduce the full character library as the original project owner, use a separate clone. Transfer the original project's `Content/Tehran` there intact under `unreal/Content/Tehran` with the applicable licenses. Keep the tracked `Content/Drive` directory. Skip both the release installer and public character rebuild in that copy. The raw studio capture library, Epic character resources and some intermediate inputs for historical art scripts stay outside the public release. Editing C++ gameplay or drive tables does not require rebaking imported graphics.

## Vehicle development without an editor

In a Visual Studio x64 developer PowerShell, run `.\Tools\Cedar\Bench.ps1` here. The standalone C++ tests use the same body and contact code with an isolated drivetrain curve. The production drivetrain uses ChaosVehiclesCore. The [Windows dynamics measurements](../docs/measurements/FinalDynamics.cedar.tsv) came from the packaged game.

All road positions are in metres in the authoring tools, with X pointing north and Y east. Convert to Unreal centimetres at the engine boundary. The 120 Hz vehicle simulation, the road surface, the street plans and the camera all share those coordinates.
