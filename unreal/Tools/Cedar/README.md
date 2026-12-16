# Cedar vehicle checks

Run these commands at the root of Studio. Original street meshes are read as
inputs. The derivation jobs generate separate body assets with their own
materials and preserve the existing screen-size bands on traffic.

## Rebuilding vehicle art

~~~powershell
$artPython = Join-Path $env:LOCALAPPDATA 'Tajrish/Work/venv/Scripts/python.exe'
& $artPython -B Tools/PanelMeshes.py
& $artPython -B Tools/CedarCoach.py
& $artPython -B Tools/CedarCabin.py
& .\Tools\Cedar\Bench.ps1 -Panels
& .\Tools\Editor.ps1 Bake 'paneldamage,cedarfinish,cedarcabin'
~~~

The generators reject stale LOD stacks. After an intentional change to
Coachwork or Glasshouse, refresh the matching authoring outputs and run
Levels.py motor before generating the impact variants.

The panel job imports 18 traffic meshes. The close-up job adds CedarRoadBody
and CrushCedarRoadBody. The cockpit job adds CedarCabin and CrushCedarCabin,
sharing the 99.4 FM radio readout and the existing Persian clock. The
damaged version also adds the matching hood and laminate fractures. The player
falls back to CedarBody and Cabin if the close-up pair is unavailable.
New materials and meshes live under /Game/Tehran,
which is included in the existing cooked directory list.

## Material data

Use the stock vehicle axes in local metres. Positive X is the front, positive
Y the right door and positive Z the roof. World-position offset is converted
from component centimetres and rotated into world space once.

| Component data | Meaning |
| --- | --- |
| 3, 4, 5 | Service brake, left indicator and right indicator |
| 6 | Time of day on the cockpit clock |
| 8 to 11 | Front, right, rear and left panel damage, normalized |
| 12 to 15 | Front Y, right X, rear Y and left X of the impact |
| 16 | Compact −1, sedan 0, market pickup 1 |
| 17 | Reverse lamps on the close-up sedan |
| 18 | Cockpit receiver, standby 0 or tracks 1 to 10 |

The outer skins, trim and lenses share PanelBend.ush. Wheel assemblies on a
moving car are independent components. Static wheels are retained in rigid
material slots, including in the reduced meshes.

## Validation

Bench.ps1 builds the standalone solver test under _work/Cedar and stores
the measurements in CedarBench.tsv. The bench substitutes a sampled torque
curve for the engine and gearbox. The production acceptance run is the
Unreal -TJCedarTest path, identified by ChaosVehiclesCore in its TSV.

The optional -Panels switch checks HLSL snippets with DXC and evaluates the
production displacement field on the authored vertices. PanelProbe.tsv
records 80 body and strike combinations. It includes peak displacement,
hood lift, sag, area rotating more than 90 degrees and new tyre intrusions.

CedarContact.tsv samples all four hub positions through complete wheel
turns on every Alloy0 mesh. Its 43,200 samples include dive, compression,
rebound, damage to either front upright and a parked car. The flat contact
plane is local to Roadbed. Fit and tilt of this plane against the actual
street must still be evaluated in gameplay. CheckContact.py also measures
the cockpit hood height after front and corner strikes and after repair.

CedarGrip.tsv measures palm release, wrist spacing and shoulder reach
through steering inputs at 30, 60 and 120 Hz. To replay recorded in-engine
ProofTurn, ProofTurn60 and ProofTurn120 runs, also use the following.

~~~powershell
$traces = Join-Path $env:LOCALAPPDATA 'Tajrish/Work/Northbound'
& $artPython -B Tools/Cedar/CheckHands.py -TraceFolder $traces
~~~

At start of free drive the game requests PSOs for the 18 damaged shells
and 4 close-up player assets with temporary hidden components. The current
shell stays visible during an outstanding request. Cold-cache tests should
include first contact with moving and parked cars and a repair immediately
after impact to check that a late shape change cannot reapply a dent.

Use the in-engine chase and quarter views to inspect the actual bake. Check
that the third stop lamp engages on braking, reversing lights are white,
damage persists through distance changes, a corner strike darkens the
near lamp, and repair restores the intact shell and marker lamps.
