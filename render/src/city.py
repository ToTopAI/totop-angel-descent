"""Aerial unit. Units in this shot are kilometres."""
import numpy as np, cv2 as cv
import moderngl as gl
from pathlib import Path
class Pass:
    def __init__(self,r):
        self.r=r
        a=np.load('data/seraph.npz')
        self.skin=r.tex(a['texture'],mip=True)
        for m,faces in [('body','skin'),('pinions','faces')]:
            r.mesh('host_'+m,'host',a[m],'3f 2f 3f',('P','tc','vane'),a[faces])
        if Path('data/valley.npz').exists():
            v=np.load('data/valley.npz')
            self.survey=r.tex(cv.imread('reference/07.png')[:,:,::-1],mip=True)
            r.mesh('river','terrain',v['ground'],'3f 2f 3f',('P','tc','data'),v['indices'])
            r.mesh('wards','streets',v['dwellings'],'3f 4f 1f',('P','stats','rangle'),v['faces'])
    def distant(self):
        r=self.r
        r.scene.use()
        r.alpha(True)
        r.c.blend_func=gl.ONE,gl.ONE
        r.plane('nimbus')
        r.alpha(True,True)
        for m in ['body','pinions']:
            r.draw('host_'+m,tex={'skin':self.skin,'tile':r.sky.volume})
        r.alpha(False)
    def near(self):
        r=self.r
        r.scene.use()
        r.alpha(True,False)
        r.c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        r.plane('shelf',tex={'tile':r.sky.volume})
        r.plane('crepuscular',tex={'tile':r.sky.volume})
        if 'river' in r.objects:
            r.alpha(True,True)
            r.draw('river',tex={'albedo':self.survey})
            r.alpha(False,True)
            r.draw('wards')
        r.alpha(False)
