"""Physical sky pass. Two independent, deep, advecting volumes separated by the wing geometry."""
import numpy as np
import moderngl as gl
from pathlib import Path
class Pass:
    def __init__(self,r):
        self.r=r
        a=np.load('data/storm.npy')
        self.volume=r.c.texture3d((128,128,128),4,a.tobytes(),alignment=1)
        self.volume.build_mipmaps()
        self.volume.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.volume.repeat_x=self.volume.repeat_y=self.volume.repeat_z=True
        k=(.72,.84,.90,1.)[min(3,r.q)]
        w=int(r.width*k+.5);h=int(r.height*k+.5)
        self.layers=[r.target(w,h) for i in range(2)]
        self.mask,self.occluder=r.target(w,h,dtype='f1',depth=True)
        self.block=False
    def draw(self,layer):
        r=self.r
        tx,buf=self.layers[layer]
        buf.use()
        r.alpha(False)
        r.plane('weather',params={'layer':layer,'occlude':int(self.block)},tex={'tile':self.volume,'facade':self.mask})
        r.scene.use()
        r.alpha(False)
        if layer==0:
            r.plane('env',tex={'field':tx})
        else:
            r.alpha(True)
            r.c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
            r.plane('mist',tex={'field':tx})
            r.alpha(False)
    def back(self):
        r=self.r
        # Full-resolution conservative visibility pre-pass. Leave the plate intact for corneal reflections.
        self.block=(r.q==3 and 3.45<r.t<8.6 and 'nave' in r.objects and 'prepass' not in r.load)
        if self.block:
            self.occluder.use()
            self.occluder.clear(0.,0.,0.,0.)
            r.alpha(False,True)
            r.draw('nave',tex={'wall':r.wall})
            r.alpha(False)
        if r.t>3.45:self.draw(0)
    def front(self):
        if self.r.t>3.45:self.draw(1)
