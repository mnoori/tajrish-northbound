"""End-of-review file and link checks on the same PC as a Second Sun build.
Run with TAJRISH_PLAN set to the review directory after publishing the guide.
No remote resources are accessed.
"""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote,urlparse
import sys,os,hashlib,json,struct,zipfile,subprocess,re
root=Path(os.environ['TAJRISH_PLAN']).resolve()
def check_links(path):
    text=path.read_text(encoding='utf-8-sig')
    if path.suffix=='.html':
        class Catalog(HTMLParser):
            def handle_starttag(self,tag,attrs):
                for k,v in attrs:
                    if k in ('href','src','poster')and v:links.append(v)
        links=[]
        Catalog().feed(text)
        links+=re.findall(r"""url\(['"](Builds/[^'"]+)['"]\)""",text)
    else:
        links=re.findall(r'\]\(([^)]*)\)',text)
    issues=[]
    for link in links:
        url=urlparse(link)
        if url.scheme or not url.path:continue
        dest=(path.parent/unquote(url.path)).resolve()
        if not dest.exists():issues.append(str(dest))
    assert not issues,(path.name,issues)
    return len(links)
def inventory(folder):
    lines=(folder/'Inventory.sha256').read_text(encoding='utf8').splitlines()
    for line in lines:
        key,rel=line.split('  ',1)
        file=(folder/rel).resolve()
        assert file.is_relative_to(folder) and file.is_file(),file
        assert hashlib.sha256(file.read_bytes()).hexdigest()==key.lower(),rel
    return len(lines)
def image(path):
    with path.open('rb')as stream:
        b=stream.read(24)
    assert b.startswith(b'\x89PNG\r\n\x1a\n'),path
    return struct.unpack('>II',b[16:])
def review():
    file=root/'Start.html'
    doc=file.read_text(encoding='utf8')
    info=json.loads(re.search(r'^const info=(.+);$',doc,re.M)[1])
    assert len(info['places'])==13
    game=Path(info['build']).resolve()
    assert game.is_file() and Path(info['browser']).is_file()
    assert Path(info['browser']).resolve()==(root/'Play in browser.lnk').resolve()
    assert (root/'Play Second Sun.lnk').is_file()
    assert (root/'Builds'/info['movie']).is_file()
    print('Game',game)
    print('Player',inventory(game.parents[1]/'Browser'),'files checked')
    points=[]
    for row in doc.splitlines():
        match=re.search(r"^\s*\['([A-Za-z0-9]+)','[^']{4,}',",row)
        if not match:continue
        name=match[1]
        path=root/'Builds'/'FieldNotes'/(name+'.png')
        if path.is_file():
            image(path)
            points.append(name)
    assert 'AWeightOfSummer'in points and len(points)>=13,points
    book=root/'Compare.html'
    view=book.read_text(encoding='utf8')
    scenes=json.loads(re.search(r'^const shots=(.+);$',view,re.M)[1])
    assert scenes
    for pair in scenes:
        a,b=[root/'Builds'/'FieldNotes'/(pair['file']+suffix+'.png') for suffix in ['Unreal','Browser']]
        assert image(a)==image(b)==(1600,900)
        assert a.read_bytes()!=b.read_bytes()
    print('Guide images',len(points),'comparison sets',len(scenes))
    for file in [file,book,root/'Plan.md',root/'Builds'/'Studio.md',root/'Builds'/'Verification.md']:
        print(file.name,check_links(file),'references')
    for dest in ['Builds/Verification.zip','Builds/Guide/Tajrish map data.zip']:
        with zipfile.ZipFile(root/dest) as z:
            assert not z.testzip(),dest
            if dest.endswith('Verification.zip'):
                assert z.read('Inventory.sha256')==(game.parent/'Credits'/'Inventory.sha256').read_bytes()
    clip=root/'Builds'/'ValiasrDrive.mp4'
    if clip.is_file() and 'ValiasrDrive.mp4' in view:
        info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(clip)]))
        tracks={s['codec_type']:s for s in info['streams']}
        assert tracks['video']['codec_name']=='h264'and tracks['audio']['codec_name']=='aac'
        assert tracks['video']['width']==1600 and tracks['video']['height']==900
        assert abs(float(tracks['video']['duration'])-float(tracks['audio']['duration']))<.30
        print('Direct drive clip',float(info['format']['duration']),'s')
if __name__=='__main__':review()
