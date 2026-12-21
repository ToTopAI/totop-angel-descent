"""Vane detail geometry for the close pass, in parametric wing coordinates."""
import numpy as np
def build(r):
    rng=np.random.default_rng(7337)
    array=[]
    for row in [-3,5,4,-2,3,2,1,-1]:
        for flank in [-1,1]:
            num=345 if row in (-1,1) else 180
            for k in range(num):
                x0=rng.uniform(-.363,.519)
                wide=rng.uniform(.29,.83)
                f1=rng.uniform(.903,1.037)
                count=rng.integers(4,11)
                seed=rng.random()
                for _ in range(count):
                    loose=rng.random()**3
                    a=max(.23,wide+rng.normal(0,.064))
                    b=f1+rng.normal(0,.024)+loose*.115
                    w=max(.00018,rng.uniform(.00032,.00205)*(1.-.59*loose))
                    detail=[x0+rng.normal(0,.0043),a*flank,b*flank,w,.73*seed+.27*rng.random(),loose,rng.random()]
                    array.append([row]+detail)
    x=np.array(array,'f')
    n=len(x);steps=12
    p=np.empty((n,steps,2,10),'f')
    p[:,:,:,0]=np.linspace(0,1,steps)[None,:,None]
    p[:,:,:,1]=[-1.,1.]
    p[:,:,:,2:]=x[:,None,None,:]
    i=np.arange(n*steps*2,dtype='i').reshape(n,steps,2)[:,:-1,0,None,None]
    idx=i+np.array([[0,2,3],[3,1,0]])
    r.mesh('wisps','fibril',p,'4f 4f 2f',('guide','data','coeff'),idx)
