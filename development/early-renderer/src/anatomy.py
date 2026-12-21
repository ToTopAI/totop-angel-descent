"""Segmented, illuminated body and secondary flight feathers of the six-winged creature."""
import numpy as np,cv2 as cv
from scipy.ndimage import distance_transform_edt as dist
from seraph import edges,blur,sstep
cv.setNumThreads(5)
def grid(nx,ny,mask=None):
    cell=np.arange(ny*nx,dtype='i').reshape(ny,nx)[:-1,:-1]
    if mask is not None:cell=cell[mask[:-1,:-1]]
    ix=cell[...,None,None]+np.array([[0,1,nx],[nx,1,nx+1]])
    return ix.reshape(-1).astype('i')
def depth(tex,z,alpha):
    h,w=alpha.shape
    y,x=np.mgrid[:h,:w].astype('f')
    y,x=576.-y,x-463.
    l=tex[:,:,:3].mean(-1)/255.
    inner=alpha>.75
    near=dist((z<3.)|(alpha<.6),return_distances=False,return_indices=True)
    relief=blur(z[near[0],near[1]],7.)
    relief=np.clip((relief-3.52)*-33.,-21.,13.)
    # Averaged thickness of the body. Large-scale relief is inverted at the roots.
    inside=blur(dist(inner).astype('f'),7.)
    arch=-21.*(1-np.exp(-inside/34.))
    small=np.clip(l-blur(l,2.4),-.3,.3)
    scales=np.clip(blur(l,1.58)-blur(l,11.),-.36,.36)
    # Distinct bulges beneath the glossy eyes.
    lobes=0.
    for u,v,sx,sy in [(303,550,36,24),(623,553,36,24),(331,722,19,24),(604,740,22,32),(344,422,16,14),(594,431,15,15),(275,379,12,8),(649,378,12,9)]:
        d=((x+463-u)/sx)**2+((576-y-v)/sy)**2
        lobes=lobes-.36*sx*np.exp(-d*.82)
    own=relief+arch+lobes-1.62*small-5.2*scales
    # Deep feather bundles and billowing inner vanes
    return (own+.000093*(x*x+1.17*y*y)+.000072*x*y+2.3*np.sin(.07*x-.048*y)).astype('f')
def skin(tex,z,alpha):
    d=depth(tex,z,alpha)
    h,w=alpha.shape
    y,x=np.mgrid[:h,:w].astype('f')
    # Store local coordinates, source UV, feather coordinates, and the layer ID.
    keep=cv.dilate(np.uint8(alpha>.016),np.ones((7,7),'uint8'))
    body=np.stack([x-463.,576.-y,d,(x+.5)/w,(y+.5)/h,x*0,y*0,y*0],-1).reshape(-1,8)
    idx=grid(w,h,keep.astype(bool))
    ids,inverse=np.unique(idx,return_inverse=True)
    verts=body[ids]
    return verts,inverse.reshape(-1),d
def pinions(d,rgba,alpha):
    rng=np.random.default_rng(75331)
    feathers=[]
    # Arc root and tip, width at the shoulder, mid-shaft camber.
    for root,tip,w,arc in [
      [(244,347),(108,196),10,14],[(265,347),(152,174),12,8],[(295,362),(196,184),7,12],
      [(274,373),(123,247),9,13],[(275,394),(145,291),7,10],
      [(360,388),(238,209),4,22],[(336,385),(260,252),4,12],
      [(268,520),(85,449),8,-9],[(229,523),(59,452),11,-14],[(234,536),(49,474),7,-16],
      [(215,551),(69,519),8,-8],[(222,569),(77,543),9,-12],[(213,582),(89,574),6,-12],
      [(246,576),(107,600),7,-13],[(311,641),(192,656),7,-12],
      [(386,616),(204,718),4,19],[(284,710),(174,817),8,18],
      [(253,755),(135,887),12,21],[(229,808),(136,928),13,24],[(246,811),(160,995),12,29],
      [(228,857),(177,986),8,13],[(264,816),(206,964),9,12],[(292,795),(240,912),8,10],
      [(432,642),(367,813),7,-3],[(394,687),(327,844),10,1],
      [(681,289),(751,169),5,6],[(649,337),(789,191),9,10],[(666,351),(813,218),10,8],
      [(681,371),(798,256),9,6],[(653,407),(759,307),8,16],
      [(694,508),(815,446),8,-9],[(732,529),(868,439),12,-10],[(721,534),(881,475),12,-14],
      [(752,552),(870,512),7,-14],[(713,572),(831,562),9,-10],[(684,581),(816,598),6,-12],
      [(711,595),(784,617),5,-7],[(644,718),(785,835),7,21],
      [(660,756),(779,906),9,23],[(646,746),(775,944),12,29],
      [(649,799),(742,973),12,25],[(667,850),(715,1018),12,29],
      [(614,805),(660,954),11,18],[(562,726),(606,889),7,14],
      [(548,726),(575,853),6,7],[(587,704),(657,854),8,9],
    ]:
        for j in range(4):
            a=np.array(root,dtype='f')
            b=np.array(tip,dtype='f')
            if j>0:
                b+=rng.normal(0,11,size=2)
                a+=rng.normal(0,9,size=2)
            feathers.append((a,b,w*(1. if j==0 else rng.uniform(.11,.51)),arc*(1. if j==0 else rng.uniform(.37,1.29)),rng.random(),0.))
    # Down along each silhouette points out toward the distal end of its respective wing.
    outline=max(cv.findContours(np.uint8(alpha>.7),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)[0],key=cv.contourArea).reshape(-1,2)
    clean=(alpha>.89)&(d<-3.)
    near=dist(~clean,return_distances=False,return_indices=True)
    for i in range(0,len(outline),6):
        pos=outline[i].astype('f')
        v=pos-[463.,576.]
        if np.linalg.norm(v)<72:continue
        v/=np.linalg.norm(v)
        n=outline[(i+8)%len(outline)]-outline[(i-8)%len(outline)]
        n=np.array([-n[1],n[0]])/max(1,np.linalg.norm(n))
        if n@v<-.82:continue
        j=1 if pos[0]>462 else -1
        axis=np.array([j,-1.18 if pos[1]<474 else (1.29 if pos[1]>662 else -.09)])
        axis=axis/np.linalg.norm(axis)
        tangent=.43*v+.33*axis+.24*n
        k=rng.uniform(22.,87.)
        a=pos-k*.69*tangent
        b=pos+rng.uniform(4.,27.)*tangent+n*rng.uniform(2.,8.)
        w=rng.uniform(.69,4.8)
        for z in range(1 if rng.random()<.76 else 3):
            feathers.append((a+rng.normal(0,2,2),b+rng.normal(0,3,2),w/(1+1.73*z),rng.normal(0,3.),rng.random(),1.))
    h,w=alpha.shape
    v,t=np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,17))
    a,b,width,bend,seed,layer=[np.asarray(i) for i in zip(*feathers)]
    a=a[:,None,None,:]
    b=b[:,None,None,:]
    width=width[:,None,None];bend=bend[:,None,None]
    seed=seed[:,None,None];layer=layer[:,None,None]
    tangent=b-a
    norm=tangent/np.linalg.norm(tangent,axis=-1,keepdims=True)
    normal=np.stack([-norm[...,1],norm[...,0]],-1)
    normal*=np.sign(normal[...,0:1]*(a[...,0:1]-463))
    curve=4*t*(1-t)*bend
    vane=(.64+.36*np.sin(t*np.pi))*(1.-np.power(t,1.45))**.68
    offset=curve+v*width*vane
    P=a+t[...,None]*tangent+offset[...,None]*normal
    X=P[...,0];Y=P[...,1]
    m=X.clip(0,w-1).round().astype('i')
    n=Y.clip(0,h-1).round().astype('i')
    rx=near[1,n,m];ry=near[0,n,m]
    mask=np.clip(alpha[n,m]*3.-1.,0.,1.)
    U=X*mask+rx*(1-mask);V=Y*mask+ry*(1-mask)
    # Feather roots lie behind the body. Arch the middle of each secondary forward.
    rz=d[ry[:,0,3],rx[:,0,3]][:,None,None]
    tz=d[ry[:,-1,3],rx[:,-1,3]][:,None,None]
    Z=rz*(1.-t)+tz*t+3.87-6.32*np.sin(np.pi*t)+1.7*seed+.93*v*v+layer*3.8+9.7*t**4
    A=np.stack([X-463.,576.-Y,Z,(U+.5)/w,(V+.5)/h,v+0*Z,t+0*Z,1.+seed+0*Z],-1)
    idx=grid(7,17)[None,:]+np.arange(len(A))[:,None]*119
    return A.reshape(-1,8),idx.reshape(-1)
if __name__=='__main__':
    tex,z,alpha=edges()
    v,i,d=skin(tex,z,alpha)
    f,j=pinions(d,tex,alpha)
    print('lumen vertices',v.shape,'filaments',f.shape)
    np.savez_compressed('data/seraph.npz',texture=tex,body=v,skin=i.astype('i'),pinions=f.astype('f'),faces=j.astype('i'))
