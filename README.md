# Tajrish · Northbound
### تهران ۱۴۰۵ · تجریش، رو به شمال

Drive down Valiasr with Radio Chenar playing. A second sun rises over Tehran at 20:17. Two receipts put the same yellow taxi in two places at once.

![The drive into Vanak Square under the second sun, captured from the Windows game](docs/images/Sun.webp)

**[Run the game](#play-on-your-laptop)** · [Change the game](#where-to-make-a-change) · [Unreal project](unreal/README.md) · [Radio credits](docs/radio/Credits.md) · [Sources and rights](NOTICE.md)

> The picture above is from the Windows build. The browser version renders its own lighter city. Use the comparison mode for the same scene in both renderers.

## Play on your laptop

Clone once. The full browser edition is checked in, including music, roads and meshes. There is no package install, API key, Unreal installation or Git LFS download for this edition. Use a recent browser with WebGL 2. Light mode offers an overhead view.

~~~sh
git clone https://github.com/mnoori/tajrish-northbound.git
cd tajrish-northbound
node tools/play.mjs
~~~

Use **Node.js 22 or later**, then open **[127.0.0.1:1405](http://127.0.0.1:1405/)**. Leave the terminal running. If port 1405 is busy, the launcher prints another address. Press Ctrl+C to stop.

If you have Python 3 instead, from the repository root run one of these commands and open the same address.

~~~sh
# macOS or Linux
python3 -m http.server 1405 --bind 127.0.0.1 --directory web

# Windows with the Python launcher
py -3 -m http.server 1405 --bind 127.0.0.1 --directory web
~~~

The game loads relative URLs, so use a local HTTP server. A direct double-click on the HTML file won't load the city. To update a clean checkout later, run `git pull --ff-only`.

**For Unreal Engine 5.9 only**, run `python unreal/restore.py` from the repository root for 1,883 optional assets (1.02 GB download). The [editor guide](unreal/README.md) covers setup and the differences between the public cast and the original Windows captures. The browser game needs none of these packs.

### First drive

| Local launch | What to try |
| --- | --- |
| [Start at Parkway](http://127.0.0.1:1405/?route=vanak&start=parkway) | Enter Free drive. Tap the speedometer to cruise. Look through the windscreen and turn on the rain. |
| [Practice a U-turn](http://127.0.0.1:1405/?start=turn) | Hold left by itself until the car stops facing north. Either pedal takes over from the assist. |
| [Drive the long loop](http://127.0.0.1:1405/?route=vanak&start=tajrish) | Follow the 13.23 km route via Parkway, Jordan, Haghani and Vanak. Return past Mellat Park. Allow about 21 minutes on cruise. |
| [Compare the two renderers](http://127.0.0.1:1405/?route=vanak&compare=1) | Move the divider between live WebGL and a Windows capture at the same viewpoint. |
| [Use Light mode](http://127.0.0.1:1405/?mode=light&route=vanak&start=parkway) | Keep the driving simulation and switch to an overhead view on slower hardware. |

Use **W** for gas, **S** to brake or reverse and **A/D** to steer. Use the on-screen controls for sound, camera, weather and recovery. English and Persian are available. The local radio includes ten tracks, recorded instruments and Tehran ambience. Choose *Instrumental only* to skip the synthetic presenter.

<div dir="rtl" lang="fa">

**شروع رانندگی** · توی مرورگر، گشت آزاد رو انتخاب کن. برای کروز روی سرعت‌سنج بزن. برای تمرین دور زدن، فقط دکمهٔ چپ رو نگه دار تا ماشین رو به تجریش بایسته. اگه تصویر روان نیست، حالت سبک رو امتحان کن. برای شنیدن رادیو کافیه صدای بازی رو روشن کنی.

</div>

## Where to make a change

Open the folder in an editor. Create a branch with `git switch -c my-first-drive`. Edit a source file and refresh the tab. The browser loads these files directly.

| Goal | Files |
| --- | --- |
| Change handling or damage | [asphalt.js](web/game/asphalt.js) implements the car. [route.js](web/game/route.js) controls traffic, progression and the opening in the median. |
| Tune the road or a junction | [layout.js](web/game/layout.js) selects the route. [Map study](docs/corridor/index.html) and [corridor tools](unreal/Tools/Corridor/README.md) describe the alignment. Open the study locally in a browser. |
| Work on materials, mirrors or rain | [render.js](web/game/render.js), [shader.js](web/game/shader.js), [cockpit.js](web/game/cockpit.js), [sunshower.js](web/game/sunshower.js) |
| Improve the UI or the story | [main.js](web/game/main.js), [atlas.js](web/game/atlas.js), [style.css](web/style.css) |
| Change the station | [audio.js](web/game/audio.js), [local audio](web/audio/), [station guide](docs/radio/Credits.md) |
| Work on the native game | [Unreal project and setup](unreal/README.md), [C++ gameplay](unreal/Source/Tajrish/), [world data](unreal/Content/Drive/), [Persian cue sheet](unreal/Voice/Cue%20sheet.csv) |

### Test a change

~~~sh
npm test
npm run test:full
~~~

The quick suite exercises the server, radio clock, both browser routes, impacts, turns and wet braking. The full suite adds complete circuits at 120 simulation updates per second. It takes longer than the quick checks. A pass says nothing about the frame rate on a particular GPU.

Run `npm run verify` on a **fresh clone** to check the original 143 browser file hashes. Edits intentionally change those hashes. The [measurements](docs/measurements/) contain the baseline data. The Windows car also has a [standalone C++ test](unreal/Tools/Cedar/README.md).

### Scope

The 3.53 km local circuit and longer loop share a designed U-turn at 729 m. Most side streets are scenery. The map, buildings, people and weather are interpretations for a fictional driving game. The native edition adds walking, dialogue, shops, a bus and a longer story. The spoken Persian is a work in progress. Browser progress stays on the current device and origin.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). The [map data](docs/corridor/Map-data.zip), [full notices](NOTICE.md) and [music credits](web/Radio-Chenar-Credits.txt) are included.
