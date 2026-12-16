"""Solar vectors in Tajrish's NEU space. June free-roam study, UTC+03:30.
Equation of time and declination following NOAA GML
https://gml.noaa.gov/grad/solcalc/solareqns.PDF
No horizon refraction, topographic masking or artificial light in this function.
"""
from math import *
from datetime import date
from pathlib import Path
def vector(hour,minute,day=date(2026,6,21),latitude=35.8069548,longitude=51.4283242):
    doy=day.timetuple().tm_yday
    lat=radians(latitude)
    gamma=2*pi/365*(doy-1+(hour+minute/60.-12.)/24.)
    c,s=cos(gamma),sin(gamma)
    equation=229.18*(.000075+.001868*c-.032077*s-.014615*cos(2*gamma)-.040849*sin(2*gamma))
    delta=.006918-.399912*c+.070257*s-.006758*cos(2*gamma)+.000907*sin(2*gamma)-.002697*cos(3*gamma)+.00148*sin(3*gamma)
    a=radians((hour*60+minute+equation+4*longitude-210)*.25-180)
    east=-cos(delta)*sin(a)
    north=cos(lat)*sin(delta)-sin(lat)*cos(delta)*cos(a)
    up=sin(lat)*sin(delta)+cos(lat)*cos(delta)*cos(a)
    assert abs(east**2+north**2+up**2-1.)<1e-10
    return degrees(atan2(east,north)),degrees(asin(up))
def bake():
    for h,m in [(6,4),(6,25),(17,41),(17,47),(18,44),(19,24),(19,43),(20,17)]:
        az,alt=vector(h,m)
        print('%02d:%02d %+9.5f %+9.5f'%(h,m,az,alt))
if __name__=='__main__':bake()
