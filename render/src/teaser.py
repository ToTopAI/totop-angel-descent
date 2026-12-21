"""Dedicated 10-second sound edit. Source picture frames 420..659 inclusive."""
from studio import *
from pathlib import Path
root=Path('mix')
n=R*10
l0=420*2000
tt=timeaxis(10.)
def bus(key,level):
    x,s=sf.read(root/f'mix_v02_{key}.wav',start=l0,frames=n)
    assert s==R and x.shape==(n,2)
    return db(level)*x
cue=bus('location',1.42)+bus('atmosphere',-.41)+bus('belfry',-.9)+bus('air_pressure',-.84)
music=bus('organ',-.68)+bus('vox',-.13)
imp=bus('impacts',-.27)
z=cue+music+imp
z=gain(z,curve([(0,.54),(.44,.84),(1.49,1.015),(2.68,1.129),(3.512,1.04),(3.93,1.04),(4.62,1.137),(5.98,1.),(6.25,.91),(6.81,.793),(7.64,.899),(8.92,.924),(9.53,.812),(10,.66)],tt))
# A new point of entry for the short cut. The bell dies away just before the eye turns.
fo=np.zeros_like(z)
mix(fo,tower(87.307,4.56),.05,-8.47,-.081)
mix(fo,impact(2.8,107.,43.653,.69,.65,.36),.037,-16.72,.01)
wh,pan=pressure(3.66,86,756,.524,.281,.68,.36)
mix(fo,wh,.014,-23.12,pan)
fo+=db(-5.19)*space(fo,ir('church',93.,7165.),.137,124.,8439.,.87)
z+=gain(fo,curve([(0,1.),(2.45,.93),(3.38,.009),(4.19,0.)],tt))
z=fade(bassMono(bp(z,27,17000)),.089,.59)
z=master(z,-15.93)
sf.write(root/'mix_10s.wav',z,R,subtype='PCM_24')
print('10-second mix: rms per second',DB(np.sqrt(np.mean(z.reshape(10,-1)**2,axis=1))).round(2))