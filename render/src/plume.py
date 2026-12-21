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
        # Crossed contour feathers, individually articulated at the canthi.
        cards=np.array([
            [1.,-.326,.77,.064,.113,.24,-.031,.799,.70],
            [1.,-.134,.67,.066,.187,.083,.024,.802,1.711],
            [-1.,-.318,.75,.055,.097,.083,.019,.794,2.31],
            [-1.,-.144,.634,.043,.182,.035,.005,.789,3.73],
            [1.,-.018,.539,.081,.011,.134,-.029,.774,4.67],
            [1.,.193,.341,.061,.006,.09,.006,.751,5.98],
            [-1.,-.063,.533,.072,.013,.091,-.014,.753,6.21],
            [-1.,-.284,.665,.039,.016,.052,-.027,.733,7.01],
        ])
        X,V=np.meshgrid(np.linspace(0,1,165),np.linspace(-1.13,1.13,47))
        coverts=np.zeros((len(cards),*X.shape,11),'f')
        coverts[...,0]=X;coverts[...,1]=V
        coverts[...,2:]=cards[:,None,None,:]
        i=np.arange(np.prod(coverts.shape[:-1])).reshape(coverts.shape[:-1])[:,:-1,:-1,None,None]
        idx=i+np.array([[0,X.shape[1],1],[1,X.shape[1],X.shape[1]+1]])
        r.mesh('coverts','remex',coverts,'3f 4f 4f',('coord','position','profile'),idx,vert='covert')
    def render(self):
        r=self.r
        if r.t<8.:return
        r.scene.use()
        r.alpha(False)
        if r.t>12.31:
            r.alpha(True)
            r.c.blend_func=gl.ONE,gl.ONE
            r.plane('halo')
            r.alpha(False)
        if r.t>16.23:
            r.plane('oculus',tex={'irisPhoto':self.iris,'skyPlate':r.sky.layers[0][0],'tile':r.sky.volume})
        r.alpha(True,True)
        r.draw('pinions',tex={'tile':r.sky.volume,'quartz':self.quartz})
        r.scene.depth_mask=False
        r.draw('wisps')
        r.scene.depth_mask=True
        if 'coverts' not in r.load:r.draw('coverts',tex={'tile':r.sky.volume,'quartz':self.quartz})
        r.alpha(False)
