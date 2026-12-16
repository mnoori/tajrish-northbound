"""Use unmodified stills from the in-engine arrivals as the destination cards."""
from Form import *
import sys, shutil
def build(label='Post'):
    store=Path(os.environ['LOCALAPPDATA'])/'Tajrish'/'Work'
    report=(store/(label+'.stops.tsv')).read_text().splitlines()
    assert len(report)==len((data/'Stops.tsv').read_text().splitlines())
    for i,row in enumerate(report):
        assert row.split()[:2]==[str(i),'pass'],row
        shot=store/(label+('_f%06d.png'%(127+90*i)))
        assert shot.is_file() and shot.stat().st_size>4096
        shutil.copyfile(shot,art/'Type'/('Postcard%d.png'%i))
    (data/'Postcards.tsv').write_text('\n'.join(report)+'\n')
if __name__=='__main__':
    import os
    build(*sys.argv[1:])
