"""Terrain reconstruction and procedural riverside architecture. Source focal plane 1748.5 px."""
from camera import *
import numpy as np, cv2 as cv
from scipy.interpolate import PchipInterpolator
from pathlib import Path
from anatomy import grid
from seraph import sstep,blur
# The two banks are traced separately in camera coordinates.
banks=np.array([
 [131.,941,1024],[155,1008,1065],[168,935,1039],[179,845,961],
 [190,807,889],[199,800,862],[209,798,873],[217,827,899],[225,862,988],[235,923,1051],
 [244,981,1105],[252,1026,1155],[263,1079,1187],[273,1122,1206],[282,1123,1217],
 [292,1129,1214],[301,1124,1209],[309,1089,1197],[316,1044,1154],[324,978,1105],
 [331,931,1071],[342,907,1038],[351,898,1028],[363,889,1021],[373,914,1034],[382,949,1061],
 [391,994,1093],[401,1055,1164],[410,1117,1217],[425,1171,1318],[449,1264,1425],[471,1343,1505],
 [509,1444,1636],[545,1554,1768],[595,1630,1811],[715,1404,1564],[920,880,1000]
 ],float)
factor=926/1620
banks*=factor
banks[:,0]+=1348.
left=PchipInterpolator(banks[:,0],banks[:,1],extrapolate=True)
right=PchipInterpolator(banks[:,0],banks[:,2],extrapolate=True)
p0=np.array([.0,.495,0.])
focal=1.061*1648.
ref=axes(17.5,0.,0.)
def ground(x,y):
    d=np.stack([(x-463.5)/focal,(824.-y)/focal,y*0.+1.],-1)@ref
    u=np.minimum(72.,.495/np.maximum(1e-6,-d[...,1]))
    return p0+u[...,None]*d
def proj(pt):
    p=(pt-p0)@ref.T
    return 463.5+focal*p[...,0]/p[...,2],824.-focal*p[...,1]/p[...,2]
def predict(x,y):
    l=left(y);r=right(y)
    edge=np.minimum(r-x,x-l)
    return edge,sstep(-2.,2.5,edge)*sstep(1442.,1451.,y)
def terrain(pic):
    y,x=np.mgrid[1368:1764,-204:1147].astype('f')
    xx=926.-np.abs(926.-np.abs(x))
    yy=1647.-np.abs(1647.-y)
    # Disrupt the far lateral edge to keep reflected patterns out of the suburbs.
    xx=xx+np.sin(yy*.31)*2.6*sstep(416,526,abs(x-463))
    sample=cv.remap(pic,xx,yy,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
    lum=cv.cvtColor(sample,cv.COLOR_BGR2GRAY).astype('f')/255.
    v=sample[:,:,2].astype('f')/255.
    P=ground(x,y).astype('f')
    d,riv=predict(x,y)
    riv=riv.astype('f')
    direct=blur(lum,.5)-blur(lum,7.3)
    details=sstep(-.106,.092,direct)*sstep(.027,.155,lum)
    h=.001+.014*details+.008*blur(details,2.8)
    h+=.005*(1.+np.sin(P[:,:,0]*3.+P[:,:,2]*3.))+.009*np.sin(P[:,:,0]*.67)**2
    h*=sstep(1390.,1438.,y)*sstep(1738.,1623.,y)
    h=h*sstep(-.6,-10.,d)+.0018*(1.-riv)
    h+=sstep(1416.,1387.,y)*sstep(1376.,1396.,y)*.074
    h+=.017*sstep(5.,19.,P[:,:,2])*(1.-riv)
    # Trace the far ridges. They sit 60-74 km out on the horizon and break the sunlit haze.
    edge=cv.cvtColor(pic,cv.COLOR_BGR2GRAY).astype('f')
    v=cv.GaussianBlur(edge,(0,0),1.3)
    ytop=np.argmax(-np.gradient(v,axis=0)[1371:1383],axis=0)+1371.
    ytop=np.convolve(np.pad(ytop,3,mode='edge'),np.ones(7)/7.,mode='valid')
    from scipy.ndimage import gaussian_filter1d
    upper=np.minimum(ytop,1377.6)
    u=np.arange(927)
    ridgeline=gaussian_filter1d(upper,9.1)+.739*np.sin(.036*u)+.254*np.sin(.091*u)+.16*np.cos(.172*u)
    gate=y-ridgeline[xx.clip(0,926).astype('i')]
    alpha=sstep(-.53,1.14,gate)
    yy=np.maximum(yy,gaussian_filter1d(upper,8.1)[xx.clip(0,926).astype('i')]+2.84)
    yy=yy.astype('f')
    # Points move up the measured ray to meet their own local height.
    fac=1.-np.minimum(h,.09)/p0[1]
    P=p0+(P-p0)*fac[:,:,None]
    P[:,:,1]=np.maximum(P[:,:,1],h)
    support=cv.dilate(np.uint8(alpha>.01),np.ones((5,5),'uint8'))
    attr=np.stack([xx/927,yy/1648,alpha,riv,details],-1)
    val=np.concatenate([P,attr],-1)
    idx=grid(x.shape[1],x.shape[0],support.astype(bool))
    return val.reshape(-1,8).astype('f'),idx
def quarters():
    rng=np.random.default_rng(314812)
    pts=[];idx=[]
    def ring_builder(base,rings,ns,rotation,tone,kind):
        # Roofs, masonry walls and trees share a closed ring loft.
        x,y,z=base
        c,s=np.cos(rotation),np.sin(rotation)
        v0=len(pts)
        ang=(np.arange(ns)+.5)*2*np.pi/ns
        w=np.cos(ang);p=np.sin(ang)
        if ns==4:w*=np.sqrt(2);p*=np.sqrt(2)
        phase=rng.random()
        for j,(dx,dz,h,tex) in enumerate(rings):
            nextRing=len(pts)
            for m in range(ns):
                x1=w[m]*dx;z1=p[m]*dz
                pts.append([x+x1*c-z1*s,y+h,z+x1*s+z1*c,tone,tex,kind,phase,ang[m]])
            if j:
                for m in range(ns):
                    a=nextRing+m;b=nextRing+(m+1)%ns
                    idx.extend([a,b,a-ns,b,b-ns,a-ns])
    def house(x,z,w,d,h,r,kind=0):
        g=rng.random()
        roof=.003+.38*min(w,d)
        ring_builder((x,0.,z),[(w,d,-.004,.37),(w,d,h,.74),(w*1.06,d*1.07,h+.0004,.11),(.00023,d*.79,h+roof,.21)],4,r,g,kind)
        if g>.7:
            ring_builder((x+.23*w,0.,z-.36*d),[(.00087,.001,h,.45),(.00087,.001,h+roof+.002,.36)],4,r,.27,0)
    def tree(x,z,b):
        v=rng.random()
        ring_builder((x,.0,z),[(b*.39,b*.39,.002,.56),(b,b,b*1.27,.42),(b*.67,b*.67,b*1.92,.68),(.0001,.0001,b*2.17,1.)],5,3.1*v,v,1)
    # Near streets and blocks. Fade into the projected surveys in the far city.
    blocks=0;trees=0
    for k in range(14):
        for j in range(15):
            a=-1.29+.177*j
            b=2.57+.176*k
            r=.26*np.sin(3.51*a+2.24*b)+.132
            c,s=np.cos(r),np.sin(r)
            for iz in range(-3,4):
                for ix in range(-4,5):
                    q=ix*.0177+rng.normal(0,.001)
                    t=iz*.0214+rng.normal(0,.001)
                    x=a+q*c-t*s;z=b+t*c+q*s
                    if abs(x)>z*.272+.13:continue
                    u,v=proj(np.array([x,0,z]))
                    prox,_=predict(u,v)
                    if prox>-22.6:continue
                    # More densely planted avenues near the quays.
                    if rng.random()>sstep(1617.,1665.,v)*.76+.014:continue
                    if rng.random()<.27 or (prox>-41.55 and prox<-22.):
                        tree(x,z,rng.uniform(.0044,.0111));trees+=1
                    else:
                        house(x,z,rng.uniform(.0058,.0083),rng.uniform(.0074,.0103),rng.uniform(.009,.022),r+rng.normal(0,.04))
                        blocks+=1
    for i in range(605):
        y=rng.uniform(1500.,1688.); side=rng.integers(0,2)
        slope=abs((left(y+.5)-left(y-.5)) if side==0 else right(y+.5)-right(y-.5))
        distance=rng.uniform(18.,36.)+slope*6.21
        x=(left(y)-distance) if side==0 else (right(y)+distance)
        x,_,z=ground(x,y)
        if rng.random()<.76:tree(x,z,rng.uniform(.0034,.008))
        else: house(x,z,.006,.009,rng.uniform(.012,.021),rng.normal(.14,.29))
    # Stone viaducts, with measured spring lines for each individual arch.
    def bridge(v,tan,spans,approach,deck):
        x0=left(v)-approach;x1=right(v)+approach
        ui=np.linspace(x0,x1,spans+1)
        vi=(ui-.5*(x0+x1))*tan+v
        screenPts=ground(ui,vi)
        for k in range(spans):
            A=screenPts[k];B=screenPts[k+1]
            start=len(pts)
            for j in range(19):
                f=j/18.
                base=A*(1-f)+B*f
                crown=1.-((k+f)/spans*2.-1.)**2
                height=deck*(.83+.22*crown)
                soffit=max(0.,(1.-((f-.5)/.446)**2))**.515*height*.79
                for h,zoff,mat in [(soffit,-.0097,.29),(height,-.0097,.62),(height,.0097,.76),(soffit,.0097,.26)]:
                    pts.append([base[0],h,base[2]+zoff,.597,mat,2.,.09,.04])
                if j>0:
                    for side in range(4):
                        a=start+j*4+side;b=start+j*4+(side+1)%4
                        idx.extend([a,b,a-4,b,b-4,a-4])
            ring_builder((A[0],0,A[2]),[(.0036,.012,-.003,.52),(.0027,.011,height+.0008,.64)],6,.05,.61,2)
    bridge(1512.2,.016,6,6.,.0182)
    bridge(1547.1,.041,7,8.,.0177)
    bridge(1574.8,.026,6,11.,.0161)
    # Gothic basilica and steeples, registered to the city-scale view.
    x,_,z=ground(222.,1468.)
    house(x,z,.043,.112,.054,.48,3)
    house(x,z,.077,.032,.06,.48,3)
    for dz,dx,h in [(0.,0.,.191),(.021,-.044,.092),(.013,.049,.104),(-.057,.031,.083),(-.041,-.067,.10)]:
        g=h/.18
        ring_builder((x+dx,0,z+dz),[(.016*g,.016*g,.026,.51),(.017*g,.017*g,h*.572,.51),(.012*g,.012*g,h*.7,.39),(.00025,.00025,h,.24)],8,.11,.55,3)
    print(blocks,'near houses',trees,'canopies',len(pts),'vertices')
    return np.asarray(pts,'f'),np.asarray(idx,'i')
if __name__=='__main__':
    v,i=terrain(cv.imread('reference/07.png'))
    a,b=quarters()
    np.savez_compressed('data/valley.npz',ground=v,indices=i,dwellings=a,faces=b)
