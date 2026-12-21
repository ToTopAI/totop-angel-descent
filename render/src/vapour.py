"""3D tileable stratocumulus and high-frequency erosion volumes for the atmospheric marcher."""
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from pathlib import Path
import time
rng=np.random.default_rng(3592317)
def scalar(n):
    return rng.standard_normal((n,n,n),dtype='f')
def unit(q):
    return (q-q.mean())/q.std()
def fractal(n,levels=(8,4,2,1,.5)):
    a=scalar(n)*0
    for i,w in enumerate(levels):
        print('octave',i,time.perf_counter()-start,flush=True)
        f=gaussian_filter(scalar(n),w,mode='wrap')
        a+=unit(f)*(.52**i)
    return unit(a)
def cellular(n,count):
    points=(np.stack(np.mgrid[:count,:count,:count],-1).reshape(-1,3)+rng.uniform(.03,.97,(count**3,3)))/count
    q=np.mgrid[:n,:n,:n].reshape(3,-1).T.astype('f')/float(n)
    d,_=cKDTree(points,boxsize=1).query(q,workers=11)
    return unit(-d.reshape(n,n,n)).astype('f')
if __name__=='__main__':
    start=time.perf_counter()
    n=128
    q=fractal(n,(9.1,4.55,2.28,1.15,.6))
    cl=cellular(n,5)
    cm=cellular(n,9)
    ch=cellular(n,17)
    ci=cellular(n,29)
    cz=cellular(n,51)
    erode=fractal(n,(4.,2.,1.,.5))
    field=unit(.71*q+.37*cl+.208*cm+.122*ch+.065*ci+.031*cz)
    billows=unit(cm+.59*ch+.34*ci+.194*cz)
    grit=unit(ch+.67*ci+.35*cz)
    f=np.stack([field,billows,grit,erode],-1)
    block=np.uint8(np.clip(f*.171+.50,0,1)*255+.5)
    np.save('data/storm.npy',block)
    print('tile',block.shape,block.mean(),time.perf_counter()-start)
