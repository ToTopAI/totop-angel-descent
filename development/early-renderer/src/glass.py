"""Passageway details. The near limestone column is rasterized out of focus on a separate layer."""
import numpy as np
import moderngl as gl
from math import *
class Pass:
    def __init__(self,r):
        self.r=r
        self.ctex,self.fbo=r.target(r.width//2,r.height//2,depth=True)
        # a composite bundle of limestone shafts separated by 12 mm joints, slightly different diameter courses
        rng=np.random.default_rng(431)
        vs=[];fs=[]
        shape=[(-1.336,.52,.737)]
        for i in range(12):
            a=i*2*pi/12+.23
            shape.append((-1.336+.68*cos(a),.52+.68*sin(a),.101 if i%3 else .141))
        for k,(x,z,rad) in enumerate(shape):
            for j in range(-5,11):
                yy=j*.54-.089
                base=rad+rng.uniform(-.006,.006)
                n=72 if k==0 else 24
                for l,(h,d) in enumerate([(-.002,-.012),(.008,-.003),(.018,0),(.516,0),(.531,-.005),(.542,-.015)]):
                    ix=len(vs)
                    for i in range(n):
                        a=2*pi*i/n
                        rr=base+d
                        vs.append((x+rr*cos(a),yy+h,z+rr*sin(a),cos(a),sin(a),j,d,k))
                        if l>0:
                            b,c=ix+i,ix+(i+1)%n
                            fs.append((b,c,b-n,b-n,c,c-n))
        r.mesh('nearcol','nearcol',np.array(vs),'3f 2f 3f',('P','N','slab'),np.array(fs))
    def render(self):
        r=self.r
        if r.t>3.7:return
        self.fbo.use()
        self.fbo.clear(0.,0.,0.,0.)
        r.alpha(False,True)
        r.draw('nearcol')
        r.scene.use()
        r.alpha(True)
        r.plane('bokeh',tex={'fg':self.ctex})
