"""Rebuild only the independent CornerArt add-on from existing Survey inputs."""
from basis import *
import stalls,corners,terraces,squares,skins
def build():
    w=Layer()
    skins.skins(w)
    stalls.create(w)
    corners.create(w)
    terraces.create(w)
    squares.create(w)
    w.finish()
if __name__=='__main__':build()
