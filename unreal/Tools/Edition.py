"""Prepare the local handoff around a packaged Windows game. Never publish it."""
from pathlib import Path
import hashlib,csv,shutil,argparse,json,zipfile,wave,os
from Screenplay import names,takes
base=Path(__file__).resolve().parents[1]
art=base/'Art'
game=base/'Content/Drive'
def info(key):return json.loads((art/key).read_text(encoding='utf-8-sig'))
def note(f,s):f.write_text(s.strip()+'\n',encoding='utf8')
def digest(f):
    h=hashlib.sha256()
    with f.open('rb') as src:
        for b in iter(lambda:src.read(2**20),b''):h.update(b)
    return h.hexdigest()
def mapkit(dst):
    atlas=dst/'Tajrish map data.zip'
    docs="""TAJRISH   /   REFERENCE DATA
© OpenStreetMap contributors
Open Database License v1.0 (ODbL)
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/
https://download.geofabrik.de/asia/iran.html

The geographic tables here, including the game route, are offered under
ODbL 1.0. The game's audiovisual work and code are separate. OSM contributors
do not endorse the game. The fictional loop and platforms are unsuitable
for real directions.

01. The extracts preserve the OSM node or way identifiers. Inspect the source,
bounds and date in the corresponding JSON metadata. Valiasr, Heights and
BusStops were derived from the same Iran extract. The query in Surrounds
identifies the additional context. The scene uses interpreted building
heights, an inferred historic street edge, smoothed street curves, a
fictional U-turn and fictionalized interiors. Rise records inferred heights.

02. The origin is OSM node 26817301 at 35.8069548 N, 51.4283242 E.
The local X axis points north and Y east. Coordinates and horizontal
distances are in metres. Z is height relative to the game's terrain datum.
Angles in the actor and map files use degrees, with yaw from north toward east.
Station is centreline travel in metres, positive offset is to the right.
The centreline height and pavement fall are design choices.

03. Avenue is the long exploration route and circuit is the short story
route. Both have six tab-separated columns giving station, X, Y, signed
curvature in inverse metres, right width and left width. Their headers in
avenue.txt and route.txt start with circuit length and station spacing.
Walk files record the 3D paths. MapFrame gives X and Y of sheet centre and
its pixels per metre at a 1080p presentation. Stops gives destination id,
sheet, X, Y, Z, heading, pitch, parked car station and car entry flag.

04. Line7 contains service stop order, adjusted station at the centre of
the bus, stop name index and observed station. Names 0 through 4 denote
Kazemi, Bagh-e Ferdows, Pesyan, Homayouni and Tajrish Terminal. Shuttle
gives lateral offset, arc length factor, body angle offset, yaw rate per
metre, steering curvature and design speed in m/s. These are uniform
samples of one loop, excluding a duplicate endpoint. Vehicle control
and the service do not represent actual transport operations in Tehran.

05. The DSM was used as visual reference for terrain around the built network.
"""+info('Map/Dem.json')['credit']+'\n'+info('Map/Dem.json')['source']+'\n'
    with zipfile.ZipFile(atlas,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('README.txt',docs)
        for f in sorted((art/'Map').glob('*.json')):
            if f.stem=='Dem':continue
            d=json.loads(f.read_text(encoding='utf-8-sig'))
            assert d
            z.write(f,'Sources/'+f.name)
        for f in sorted(game.iterdir()):
            if f.name in ('avenue.txt','avenue.tsv','route.txt','circuit.tsv','Bays.tsv','Line7.tsv','MapFrame.tsv','Shuttle.tsv','Stops.tsv','Corner.tsv') or f.suffix=='.walk':
                z.write(f,'Route/'+f.name)
    with zipfile.ZipFile(atlas) as z: assert not z.testzip()
def credits(dst):
    dst.mkdir(exist_ok=True,parents=True)
    scans=list(info('Scans/source.json').values())+info('Scans/sky.json')
    assets=info('Cast/credits.json')
    assert all(a['license']=='CC0-1.0' for a in scans+assets)
    names=sorted(set('   '+', '.join(a['authors'])+'  /  '+a['source'] for a in scans))
    credit="""TAJRISH   /   NORTHBOUND
تهران ۱۴۰۵   •   رو به شمال

Original interactive fiction set in a reimagined Tajrish.
Built with Codex, Unreal Engine 5.9 and original assets.
Fictional businesses, people and events. All voices are synthetic.
This Windows preview is for local evaluation.

The short drive and Second Sun story share the original district.
The optional extended drive includes a designed Parkway and Vanak loop.
Connecting turns, traffic, buildings and road grades are interpretive.
Open Valiasr.html here for the bilingual route, coverage and sources.
The two map data archives are distributed separately from the game art.
Chenar's full music and field recording credits are in Radio-Chenar-Credits.txt.

RUNTIME AND CHARACTERS
Second Sun uses Unreal® Engine. Unreal® is a trademark or registered trademark of Epic Games, Inc. in the United States of America and elsewhere.
Unreal® Engine, Copyright 1998 – 2026, Epic Games, Inc. All rights reserved.
https://www.unrealengine.com/eula/unrealengine
Fictional facial geometry, textures and hair resources made with Epic MetaHuman.
https://www.metahuman.com/
Body meshes and selected wardrobe patterns adapted from MakeHuman community assets (CC0 1.0). Source manifest in Cast.json.
https://github.com/makehumancommunity/makehuman
https://creativecommons.org/publicdomain/zero/1.0/

CITY DATA
© OpenStreetMap contributors, Open Database License 1.0.
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/
Map sources and route tables accompany this copy in Tajrish map data.zip.
Iran extracts from Geofabrik, with local extracts from OSM and Overpass.
https://download.geofabrik.de/asia/iran.html
Terrain for distant landforms
"""+info('Map/Dem.json')['credit']+"""
https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM

TYPE
Vazirmatn, Manrope, Barlow Condensed and Noto Nastaliq Urdu.
The original SIL Open Font License notices and copyright holders are in this folder.
https://fonts.google.com/
Persian type was shaped offline with HarfBuzz.

MUSIC AND SOUND DESIGN
The score combines original arrangements and programming with licensed instrumental performances and location recordings. See Radio-Chenar-Credits.txt for track information, performers, sources, modifications and licenses. The voice work uses local synthetic guides, independent line readings, speaker matching, editorial cuts and game-specific processing. No model weights are required for gameplay.

Persian VITS TTS — created by Ali Fathi
https://github.com/alifthi
https://huggingface.co/alifthi/persian-TTS
CC BY 4.0   https://creativecommons.org/licenses/by/4.0/
The guide voices were trimmed, combined and used as reference speech. Credit for LibriTTS to Zen et al., LibriTTS-R to Koizumi et al., and FLEURS to Conneau et al. and Google (CC BY 4.0).
https://www.openslr.org/141/
https://huggingface.co/datasets/google/fleurs

Aava Persian speech synthesis by KEYHAN-A (Apache 2.0)
https://huggingface.co/KEYHAN-A/aava-tts-persian-3b
SNAC by Hubert Siuzdak (MIT)
https://huggingface.co/hubertsiuzdak/snac_24khz
Persian Chatterbox by Ramin Mahmoodi (MIT), built on Chatterbox by Resemble AI
https://huggingface.co/ramin-mahmoodi/Chatterbox-Persian-Expressive
https://huggingface.co/ResembleAI/chatterbox
OpenVoice V2 by MyShell (MIT)
https://huggingface.co/myshell-ai/OpenVoiceV2

MATERIAL STUDIES AND SKY
Original graphics and texture artwork include OpenAI-generated imagery.
Additional CC0 surfaces and sky lighting are from Poly Haven.
https://polyhaven.com/license
"""+'\n'.join(names)
    note(dst/'Credits.txt',credit)
    shutil.copyfile(art/'Cast/credits.json',dst/'Cast.json')
    for f in (art/'Fonts').glob('*-OFL.txt'):shutil.copyfile(f,dst/f.name)
    mapkit(dst)
def voicekit(dst):
    dst.mkdir(parents=True,exist_ok=True)
    audio=art/'Audio'
    entries=[]
    def log(k,fa,en,t,d,v0,v1):
        assert d.is_file(),d
        with wave.open(str(d),'rb') as w:tsec=round(w.getnframes()/w.getframerate(),3)
        entries.append([k+'.wav',fa,en,t,v0,v1,tsec])
    for key,(role,fa,en,*_) in takes.items():
        sp=names[role]
        log(key,sp[0],sp[1],role,audio/('VO_'+key+'.wav'),fa,en)
    stops=[
        ('ایستگاه بعدی، کاظمی.','Next stop, Kazemi.'),
        ('ایستگاه بعدی، باغ فردوس.','Next stop, Bagh-e Ferdows.'),
        ('ایستگاه بعد، پسیان.','Next stop, Pesyan.'),
        ('ایستگاه بعد، همایونی.','Next stop, Homayouni.'),
        ('ایستگاه بعدی، پایانه‌ی تجریش. روز خوبی داشته باشین.','Next stop, Tajrish Terminal. Have a good day.'),
        ('به خط هفت خوش اومدین.','Welcome to Line 7.'),
        ('داریم می‌رسیم باغ فردوس، روبه‌روی موزه‌ی سینما.','We’re getting to Bagh-e Ferdows, opposite the Cinema Museum.')]
    for i,(fa,en) in enumerate(stops):
        k='PA%d'%i
        log(k,'بلندگوی اتوبوس','SHUTTLE','PA',audio/(k+'.wav'),fa,en)
    assert len(entries)==len(set(p[0] for p in entries))
    with (dst/'Cue sheet.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['File','شخصیت','Speaker','Role','متن فارسی','English subtitle or guide','Guide seconds'])
        w.writerows(entries)
    note(dst/'Record a new line.txt',"""SECOND SUN   /   LOCAL VOICE PACKS
فایل صداگذاری رو با اسم نوشته‌شده توی جدول، کنار همین راهنما بذارین.
بعد بازی رو ببندین و دوباره باز کنین.

Open Cue sheet.csv to find the line. For Laleh's first question, the
filename is hello.wav. Put only the lines you want to replace in this
folder. Quit and relaunch the game to hear the change. If the recording
is removed, the original line will play again. Save your originals
separately. Each local override is read by this computer.

Use uncompressed PCM WAV, 16-bit, mono or stereo, 8 to 96 kHz.
A mono 48 kHz file is a good default. Each file must be between 80 ms
and 30 seconds, under 8 MiB. Keep leading and trailing silence short.
Aim close to the guide timing to preserve the conversational rhythm.
The script is a dialogue cue sheet. A few synthetic performances vary
slightly in phrasing. The text in this CSV is for recording reference.
Editing it does not change the game's subtitles or story.

The game derives lip motion from the sound. An optional hello.mouth file
overrides this for a detailed facial edit. Write a pair of numbers per
line every 20 ms. The first is jaw opening from 0 to 1 and the second
is rounding from -1 to 1. Provide one row per 20 ms, rounded up.
Announcements PA0 through PA6 are single clips. Include any desired
loudspeaker sound and chime in the replacement. They have no mouth track.

Local overrides in the Saved/Voice folder, if present, take priority
over this shared folder. Use only performances you have rights to use.
""")
    return entries
def make(folder,verify=True):
    if verify:
        assert (folder/'Tajrish.exe').is_file()
        assert list(folder.glob('Tajrish/Content/Paks/*.ucas'))
    credits(folder/'Credits')
    if (art/'Chenar'/'Credits.txt').is_file():
        shutil.copyfile(art/'Chenar'/'Credits.txt',folder/'Radio-Chenar-Credits.txt')
        shutil.copyfile(art/'Chenar'/'Credits.txt',folder/'Credits'/'Radio-Chenar-Credits.txt')
    maps=Path(os.environ.get('TAJRISH_PLAN',str(base.parent)))/'docs/corridor'
    for item,name in [('Map-data.zip','Valiasr map data.zip'),('index.html','Valiasr.html')]:
        source=maps/item
        if verify or source.is_file():
            if name=='Valiasr.html':
                html=source.read_text(encoding='utf-8-sig')
                assert 'Map-data.zip' in html
                (folder/'Credits'/name).write_text(html.replace('Map-data.zip','Valiasr%20map%20data.zip'),encoding='utf8')
            else:
                shutil.copyfile(source,folder/'Credits'/name)
    lines=voicekit(folder/'Voice')
    metadata=folder/'Credits/Inventory.sha256'
    rows=[]
    for f in sorted(folder.rglob('*')):
        if not f.is_file() or f==metadata:continue
        key=f.relative_to(folder).as_posix()
        if '/Saved/' in key or key.startswith(('Voice/', 'Tajrish/Saved/')):continue
        rows.append(digest(f)+'  '+key)
    note(metadata,'\n'.join(rows))
    print('Files',len(rows),'Voice cues',len(lines),'Directory',folder)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--preview',action='store_true')
    options=p.parse_args()
    make(options.folder.resolve(),not options.preview)
