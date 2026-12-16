"""Verified data for the local synthetic cast's tone-colour matching pass."""
from VoiceLabSource import fetch,cache
if __name__=='__main__':
    (cache/'continuity'/'converter').mkdir(exist_ok=True,parents=True)
    fetch('continuity','myshell-ai/OpenVoiceV2','f36e7edfe1684461a8343844af60babc2efbb727','mit',['converter/config.json','converter/checkpoint.pth','README.md'])

def distribution():
    import hashlib,urllib.request
    # Thin inference-only library, upstream MIT license with the local copy.
    files={
        "LICENSE": "2d29d020b993b9c21e30aa6fc6c97737f34594b8",
        "openvoice/models.py": "b7c659a0f6347de37adc9362d873cd48eee840ef",
        "openvoice/modules.py": "d659a32626bdc34eae8650961611948a3405928b",
        "openvoice/attentions.py": "5c410f07a6751bedfb94bb0d169f3f36f797ee45",
        "openvoice/commons.py": "d3fa07f65b1681e1f469b04b2fe689b7c174eaaa",
        "openvoice/transforms.py": "a11f799e023864ff7082c1f49c0cc18351a13b47"
}
    for name,digest in files.items():
        file=cache/'continuity'/'python'/name
        file.parent.mkdir(exist_ok=True,parents=True)
        def verify(b):
            return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==digest
        if file.exists() and verify(file.read_bytes()):continue
        with urllib.request.urlopen('https://raw.githubusercontent.com/myshell-ai/OpenVoice/main/'+name,timeout=30) as r:b=r.read()
        if not verify(b):raise ValueError('Version changed, inspect before use '+name)
        file.write_bytes(b)
        print(name,flush=True)
if __name__=='__main__':distribution()
