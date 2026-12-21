"""Close-up of the third principal covert. All coordinates are wing-local."""
import numpy as np, cv2 as cv
import moderngl as gl
from pathlib import Path
class Pass:
    def __init__(self,r):
        self.r=r
        self.quartz=r.tex(cv.imread('reference/04.png')[:,:,::-1],mip=True)
        self.iris=r.tex(cv.imread('reference/06.png')[:,:,::-1],mip=True)
        # The wing is made of individual, ribbed surfaces. The rachis has denser loops.
        rows=np.array([5,4,3,-3,2,-2,1,-1])
        v=np.unique(np.r_[np.linspace(-1.27,1.27,81),np.linspace(-.064,.064,31)])
        x=np.linspace(-.45,.45,319)
        R,V,X=np.meshgrid(rows,v,x,indexing='ij')
        mesh=np.stack([X,V,R],-1)
        i=np.arange(len(rows)*len(v)*len(x)).reshape(R.shape)[:,:-1,:-1,None,None]
        idx=i+np.array([[0,len(x),1],[1,len(x),len(x)+1]])
        r.mesh('pinions','remex',mesh,'3f',('param',),idx)
        import fringe
        fringe.build(r)
    def render(self):
        r=self.r
        if r.t<8.:return
        r.scene.use()
        r.alpha(False)
        if r.t>16.23:
            r.plane('oculus',tex={'irisPhoto':self.iris,'skyPlate':r.sky.layers[0][0],'tile':r.sky.volume})
        r.alpha(True,True)
        r.draw('pinions',tex={'tile':r.sky.volume,'quartz':self.quartz})
        r.scene.depth_mask=False
        r.draw('wisps')
        r.scene.depth_mask=True
        r.alpha(False)
