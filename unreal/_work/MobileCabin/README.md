# Cedar phone cockpit

The three runtime files form one version. Keep the rest of this staging folder out of the game.

| Staged file | Destination below the web root |
| --- | --- |
| `cockpit.js` | `game/cockpit.js` |
| `data/cedar-cabin.tjz` | `data/cedar-cabin.tjz` |
| `data/cedar-fascia.tjz` | `data/cedar-fascia.tjz` |

The two compressed data files total 489,296 bytes. They hold the Cedar dashboard and hood, moving hands, steering wheel, dial needles, pendulum, windshield wipers, 493 droplet highlights, three mirrors and the original printed gauges. The cockpit adds two draws and 44,772 triangles. A private 1,024 × 1,024 atlas occupies about 5.33 MiB including mipmaps. The module borrows texture unit 14 for the two draws, then restores the city texture. The rear render target belongs to the caller and stays separate from the cockpit atlas.

## Integration

Use the existing renderer after its base texture load. Load the cockpit on demand and keep the existing onboard view during loading or in case of failure.

```js
const {loadCockpit}=await import('./cockpit.js')
this.cockpit=await loadCockpit(this)
```

For the onboard camera, use `this.cockpit.view(player,sim,this.aspect)` in place of the regular camera. Keep photo and look-back views on their current paths. For rear rendering, call `this.cockpit.mirrorView(player,384/112)` and render the normal rear camera with the player hidden into a 384 × 112 color FBO. The scene should remain horizontally unflipped. The cabin mesh handles the horizontal reversal and the shader inverts the FBO's vertical coordinate. The wing mirrors use outer crops of that same feed. They share its viewpoint.

After the scene and weather post-process have finished, bind the final output with a full-size viewport and draw the interior.

```js
if(c.cabin)this.cockpit.draw(this,c,player,sim,sim.preset||0,this.rearTexture)
```

Pass the rear color WebGLTexture, or null for a reflective tint while the first frame is pending. The cockpit clears depth only and leaves depth testing enabled. `sim.preset` is 0 for off and 1–10 for the current track. `sim.rain` operates both wipers and `sim.wet` drives the droplet fade. Stopping rain allows the blades to finish the current stroke. The dashboard reads `sim.rpm` if available, otherwise it follows the gear thresholds and ratios from the phone engine audio. The selected car controls the hood color. On narrow portraits, the far right of the clock can fall outside the view.

On teardown call `this.cockpit?.dispose()`. The renderer owns the mirror texture and must dispose of that separately.

## Verification

Run these offline from this directory using the Studio art environment.

```powershell
$artPython = Join-Path $env:LOCALAPPDATA 'Tajrish/Work/venv/Scripts/python.exe'
& $artPython -B Author.py
node Check.mjs
& $artPython -B Preview.py
& $artPython -B CheckSweep.py
```

- `Author.py` reads the original model and art files and records their hashes in `manifest.json`. The printed PNGs travel unchanged inside the package.
- `Check.mjs` uses the real mobile mesh reader, a WebGL call recorder and 816 exercise frames to check the instrument and hand poses, 11 receiver states, rain transitions, mirror switching and texture restoration. Its optional first argument is the mobile game module directory.
- `Preview.py` replays the recorded data against native OpenGL ES 3 via ANGLE. It uses a neutral background and colored mirror gradient so that clipping and orientation can be inspected independently of the world. The 12 preview renders are test fixtures only. An installed ANGLE library directory is required.
- `CheckSweep.py` measures the final quantized geometry over 481 sweep angles. The minimum blade gap is 48.94 mm, pillar clearance is at least 60.08 mm, and 235 glints inside the swept area clear within 1.11 ms of blade passage. The remaining droplets sit outside the swept area.
