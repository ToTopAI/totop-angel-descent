"""Single, camera-facing measured relief of the cathedral. 
The registered reference views are texture sources, never interpolated in time.
Coordinate conventions X right, Y up, +Z forward. Distances in metres.
"""
import numpy as np, cv2 as cv
from pathlib import Path
from scipy.ndimage import distance_transform_edt
cv.setNumThreads(6)
def sstep(x,a,b):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def unit(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-7)
def remap(a,x,y):return cv.remap(a,x.astype('f'),y.astype('f'),cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101)
def saveTex(name,tex): 
    np.save('data/'+name+'.npy',np.ascontiguousarray(tex))
def soften(x,r):return cv.GaussianBlur(x,(0,0),r)
def edge_mask(pic,depth):
    h,w=depth.shape
    y,x=np.mgrid[:h,:w]
    b,g,r=cv.split(pic.astype('f'))
    # seeded architecture/sky segmentation with trimap refinement
    m=(depth>.68).astype('uint8')
    m[(y<260)&((abs(x-380)>55)|(y<140))]=0
    m[y>1000]=1
    m[(y<196)&(abs(x-381)<31)&(y>137)]=1
    broad=cv.dilate(m,np.ones((47,47),'uint8'))
    tight=cv.erode(m,np.ones((34,34),'uint8'))
    trimap=(m+2).astype('uint8')
    trimap[tight>0]=1;trimap[broad==0]=0
    trimap[(r>g+10)&(g>b+4)&(broad>0) & (y>195)]=1
    trimap[(r<60)&(g<63)&(broad>0)]=1
    cv.setRNGSeed(16)
    cv.grabCut(pic,trimap,None,np.zeros((1,65)),np.zeros((1,65)),5,cv.GC_INIT_WITH_MASK)
    alpha=(trimap%2).astype('f')
    alpha[(y>860)&(x>650)&(x<850) & (y>920)]=1
    # trim soft sky overhangs from ironwork
    alpha[(y<460)&(abs(x-381)<150)&(b>75)&(b>r+2)]=0
    alpha[(y<197)]=0
    reg=(y<201)&(y>144)&(abs(x-382)<30)
    alpha[reg]=sstep(125.-g,21,81)[reg]
    # retain only the connected assembly and remove the original pigeons
    num,labels,stats,_=cv.connectedComponentsWithStats((alpha>.35).astype('uint8'))
    keep=(stats[:,4]>30)
    keep[0]=False
    alpha*=cv.dilate(keep[labels].astype('uint8'),np.ones((3,3),'uint8'))
    border=cv.dilate(alpha,np.ones((3,3),'uint8'))-cv.erode(alpha,np.ones((3,3),'uint8'))
    edge=np.minimum(1,soften(alpha,.5)*1.05)
    alpha=np.where(border>.1, edge, alpha)
    alpha[y>1020]=1
    return alpha
def rays(u,v,cx,cy,f,a):
    x=(u-cx)/f;y=(cy-v)/f
    ca=np.cos(np.deg2rad(a));sa=np.sin(np.deg2rad(a))
    return np.stack([x,sa+ca*y,ca-sa*y],-1)
def build():
    lo=cv.imread('reference/01.png')
    hi=cv.imread('reference/02.png')
    dep1=np.load('data/relief01.npy')
    dep2=np.load('data/relief02.npy')
    alpha=edge_mask(hi,dep2)
    # Upper spire width 52 px at the cross. The 3D ironwork uses this for the absolute camera scale.
    y,x=np.mgrid[0:3192,0:928].astype('f')
    x1,y1=cv.split(cv.perspectiveTransform(cv.merge([x,y]),np.linalg.inv(np.load('data/tie12.npz')['H'])))
    # The first and second photos overlap on the lower part of the rose.
    # Calibrate the lower jamb neutral gray in the overlapped section.
    ucv=remap(lo,x1,y1).astype('f')[:,:,::-1]
    lcv=remap(hi,x,y).astype('f')[:,:,::-1]
    w=sstep(y1,78.,159.)
    w*=sstep(x1,55.,100.)*sstep(x1,933.,910.)
    w=np.maximum(w,sstep(y1,381.,540.))
    xmin=np.interp(y1,[-50,0,102,304,503,734,1100,1330,1400,1647],[110,103,75,58,47,33,23,25,21,7]).astype('f')
    edgeX=xmin+np.abs(x1-xmin)
    edgeX=925.-np.abs(edgeX-925.)
    # avoid sampling masonry for the near arcade column
    # Parameterise the foreground cobbles by forward distance so the visible pavement
    # continues through the bottom of the camera frustum without mirrored joints.
    g=np.maximum(y1-1487.,0.)
    gY=y1-g+.398*g+49.*(1.-np.exp(-g*.0123))
    gx=518.+(edgeX-518.)*(1.-.18*(1.-np.exp(-g*.0067)))
    ucv=remap(lo,gx,gY)[:,:,::-1].astype('f')
    # frequency-separated correction for limestone exposure across the seam
    diff=soften(lcv-ucv,13)
    col=lcv+(ucv+np.clip(diff,-23,23)*sstep(y1,334,140)[:,:,None]-lcv)*w[:,:,None]
    col=np.clip(col,0,255)
    al=remap(alpha,x,y)
    al[y>995]=1.
    _,ii=distance_transform_edt(al<.5,return_indices=True)
    nearest=col[ii[0],ii[1],:]
    col=np.where((al<.55)[:,:,None],nearest,col)
    # Unbake just the pale fringe of the prerecorded overcast sky, to avoid a matte seam when the sun passes behind the tower
    col*=1.-.25*(1.-sstep(al,.4,1.))[:,:,None]
    al=np.clip(al,0,1)
    rgba=np.concatenate([col/255.,al[:,:,None]],-1)
    # Projection model from two calibrated viewpoints, camera centres coincident
    a1=13.37; f1=1710.
    a2=a1+np.rad2deg(np.arctan(824/f1)+np.arctan((1222.-824.)/1390.))
    print('calibration',a1,a2)
    rlo=rays(x1,y1,518.,824.,f1,a1)
    rhi=rays(x,y,463.,824.,1390.,a2)
    mw=sstep(y1,-110.,389.)[:,:,None]
    r=rhi/rhi[:,:,2:3]*(1.-mw)+rlo/np.maximum(rlo[:,:,2:3],.5)*mw
    # ray-space DPT relative disparity, constrained by the vertical spire and the slab elevations
    zd2=dep2.copy()
    ski=distance_transform_edt(zd2<.95,return_distances=False,return_indices=True)
    zd2=zd2[ski[0],ski[1]]
    z2=remap(zd2,x,y)
    z1=remap(dep1,edgeX,y1)
    centerdepth=np.interp(y,[0.,240.,580.,940.,1170.,1430.],[1.15,1.4,2.1,2.90,3.49,3.71]).astype('f')
    farwall=28.8+2.4*sstep(y,1000.,200.)+np.clip((centerdepth-z2)*3.2,-3.2,7.5)*sstep(y,180,790)
    nearwall=28.8-np.clip((z1-.48)*9.3,-2.,4.0)
    blend=sstep(y1,0.,341.)
    z=farwall*(1-blend)+nearwall*blend
    # place the 3 weathered steps and plaza on their own corresponding relief planes
    z+=.11*(soften(col[:,:,1],2.4)-col[:,:,1])/62.
    z=z*(1-sstep(y1,1240,1291))+(27.2+np.clip((.57-z1)*5.,-.65,.65))*sstep(y1,1240,1291)
    for loc in [1297,1316,1334,1353]:
        z-=sstep(y1,loc,loc+4.5)*.57
    t=sstep(y1,1350.,1374.)
    # radial ground range inferred from the cobbles 
    ground=25.0/(1.+np.maximum(0,y1-1355.)*.0133)
    z=z*(1-t)+ground*t
    pts=r*z[:,:,None]
    # Flatten the forecourt to the true walking plane with a smooth join to the lowest step
    g=sstep(y1,1343.,1385.)
    yground=pts[:,:,1]
    floor=np.clip(-2.05/np.minimum(-.01,r[:,:,1]),3.,27.)
    pts=pts*(1.-g[:,:,None])+g[:,:,None]*r*floor[:,:,None]
    # preserve padded normals at the mesh boundary
    grid=3
    support=cv.dilate((al>.07).astype('uint8'),np.ones((15,15),'uint8'))[::grid,::grid]
    pos=pts[::grid,::grid].astype('f')
    dx=np.gradient(soften(pos,1.1),axis=1)
    dy=np.gradient(soften(pos,1.1),axis=0)
    nn=unit(np.cross(dx,dy))
    va=np.concatenate([pos,nn,((x[::grid,::grid]+.5)/x.shape[1])[:,:,None],((y[::grid,::grid]+.5)/x.shape[0])[:,:,None]],-1)
    k=np.arange(len(va)*va.shape[1],dtype='i').reshape(va.shape[:2])
    ids=np.stack([k[:-1,:-1],k[1:,:-1],k[1:,1:],k[1:,1:],k[:-1,1:],k[:-1,:-1]],-1)[support[:-1,:-1].astype('bool')]
    np.savez_compressed('data/nave.npz',vertices=va.astype('f').reshape(-1,8),indices=ids.reshape(-1).astype('i'),texture=(rgba*255.+.5).astype('uint8'))
    for ix,iy in [(381,169),(395,454),(365,820),(385,1200),(377,1430),(379,2011),(357,2517)]:
        p=pts[iy,ix];print((ix,iy),np.round(p,2),np.rad2deg(np.arctan2(p[1],p[2])))
    cv.imwrite('work/church_alpha.png',np.uint8(al[:1050]*255))
    cv.imwrite('work/church_join.jpg',col[1040:1720,:,::-1].astype('uint8'))
if __name__=='__main__':build()
