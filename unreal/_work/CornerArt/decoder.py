"""Use the exact shipping mobile decoder with memory-only GL calls."""
from basis import *
import subprocess

def verify():
    src=(ROOT/'Tools'/'Corridor'/'mobile_verify.mjs').read_text('utf8')
    src=src.replace("const stage=path.resolve(folder,'../../_work/MobileSurvey')","const stage=folder")
    src=src.replace("const data=path.join(stage,'data/survey')","const data=path.resolve(stage,'../MobileSurvey/data/survey')")
    src=src.replace("path.join(data,'city.tjz')","path.join(stage,'Mobile/city.tjz')")
    src=src.replace("['ValiasrGuide0729'", "['ParkwaySlow','ParkwayStop','AvenueSignal','CornerKiosk0','CornerVanak','CornerMellat','ValiasrGuide0729'")
    src=src.replace("const report={package:", """const keyviews=[2299,2323,2343.68,2380.49,2486,3012,3321,3448,6892,6945.74,6962,7050,9142,10626,10672.8]
const landmarkViews=keyviews.map(t=>view(t,19/9,1))
console.log('Landmark views',JSON.stringify(landmarkViews))
for (const key of ['ParkwayStop','ParkwaySlow']){
 const m=batch.find(v=>v.label===key)
 assert.equal(m.instances.length,2)
}
const report={landmarkViews,package:""")
    check=STAGE/'verify.mjs'
    assert "const stage=folder" in src
    write(check,src)
    subprocess.run(['node',str(check)],cwd=STAGE,check=True)
if __name__=='__main__':verify()
