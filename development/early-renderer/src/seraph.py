"""Build a camera-calibrated six-wing maquette and a set of individual pinions.
World space is measured in km from the city centre. Source colours are a material atlas.
"""
import cv2 as cv,numpy as np
from scipy.ndimage import distance_transform_edt as dist
from camera import axes
from pathlib import Path
cv.setNumThreads(5)
def sstep(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def blur(x,r=.7):
    return cv.GaussianBlur(x,(0,0),r)
def edges():
    ref=cv.imread('reference/07.png')[:1100]
    z=np.load('data/relief07.npy')[:1100]
    h,w=z.shape
    y,x=np.mgrid[:h,:w].astype('f')
    b,g,r=cv.split(ref.astype('f'))
    tone=r-b
    rx=np.abs(x-463.)
    # Angular distance from the thin decorative rim, to remove that practically circular feature from the albedo.
    ring=np.abs(np.sqrt(((x-462.)/276.2)**2+((y-574.)/262.9)**2)-1.)*272.
    depth=(z>2.1).astype('uint8')
    d1=dist(depth==0).astype('f')
    d2=dist(depth>0).astype('f')
    signed=d1-d2
    weight=(d1<6).astype('uint8')+2
    weight[d1>22]=0
    weight[(d2>7)]=1
    weight[(tone>19)&(d1<7)&(r>50)]=1
    weight[(tone<1)&(r<137)&(d1>1)]=0
    weight[(d1>1)&(ring<4.4)&(tone>60)]=0
    cv.setRNGSeed(7)
    cv.grabCut(ref,weight,None,np.zeros((1,65)),np.zeros((1,65)),4,cv.GC_INIT_WITH_MASK)
    out=weight%2
    # Fill shadowed roots, but keep the fine, open cuts at the tips.
    small=dist(out==0)
    out[(d2>4.) & (small<2.2)]=1
    out[(d1>12.) & (tone<20)]=0
    out[(d1>3)&(ring<4.5)]=0
    out[(d1>0)&(tone<5)&(g<173)]=0
    nc,lab,stats,_=cv.connectedComponentsWithStats(out)
    keep=stats[:,4]>=30
    keep[0]=False
    out=keep[lab].astype('uint8')
    # Trim the parts of the light ring and luminous background that pass directly
    # behind the six leading edges. Deliberately retain the natural uneven feather tips.
    for contour in [
        [(219,388),(238,397),(267,416),(267,420),(248,412),(222,425)],
        [(676,413),(669,402),(689,389),(729,378),(739,414),(697,437)],
        [(148,415),(239,403),(232,454),(200,470),(183,462)],
        [(689,438),(750,421),(745,462),(702,479)],
        [(288,267),(369,279),(353,346),(336,341),(314,323)],
        [(127,770),(161,766),(201,739),(228,706),(250,698),(291,672),(344,641),(278,682),(232,745),(181,811),(148,859),(133,859)],
        [(128,794),(212,735),(168,834),(144,894),(131,888)],
        [(279,858),(324,790),(326,817),(310,854)],
        [(556,837),(567,824),(588,842)],
        [(452,708),(466,655),(495,687),(518,736),(530,769),(540,800),(520,773)],
        [(366,786),(440,668),(462,647),(453,739),(388,812)],
        [(710,192),(789,195),(727,236),(678,283),(691,252)],
        [(425,447),(466,515),(515,435),(497,439),(502,396),(444,359)],
        [(469,443),(547,334),(578,314),(604,282),(699,235),(626,325),(583,369),(550,407),(528,437),(492,482)],
        [(617,660),(657,681),(698,720),(757,755),(769,687),(720,665),(651,650)],
        [(163,882),(156,848),(146,891),(148,909)],
        [(324,483),(263,484),(226,479),(223,469),(265,447)],
        [(608,479),(632,484),(687,477),(696,449),(670,436)]
    ]:
        gate=cv.fillPoly(np.zeros_like(out),[np.int32(contour)],1)
        out[(gate>0)&(d2<4.2)]=0
    for contour in [
        [(119,872),(145,855),(200,784),(158,893),(138,942)],
        [(312,822),(329,802),(366,778),(358,833),(313,849)],
        [(514,775),(529,780),(589,877),(494,840)],
        [(648,681),(707,716),(755,760),(749,787),(689,726)],
        [(357,722),(454,649),(459,682),(373,825)]
    ]:
        gate=cv.fillPoly(np.zeros_like(out),[np.int32(contour)],1)
        out[(gate>0)&(d2<2.1)]=0
    _,cc,stats,_=cv.connectedComponentsWithStats(out)
    out=np.uint8(cc==np.argmax(stats[1:,4])+1)
    inner=dist(out>0)
    out[(inner<3)&(d1>0)&(tone<7) & (r<142.)]=0
    mask=out.astype('f')
    # colour unmixing across the last two texels preserves subpixel silhouettes.
    matte=sstep(3.,46.,tone)*sstep(42.,102.,r)
    matte=np.maximum(matte,sstep(142.,251.,b))
    trimap=blur(cv.dilate(mask,np.ones((3,3),'uint8')),.86)
    alpha=blur(mask,.63)*.72+.28*matte*trimap
    alpha=np.maximum(alpha,sstep(1,3.,inner))
    alpha*=sstep(22.1,16.,d1)
    alpha*=1.-sstep(1.,5.,d1)*sstep(5.,2.,ring)
    alpha=np.clip(alpha,0,1).astype('f')
    fg=alpha>.64
    near=dist(~fg,return_distances=False,return_indices=True)
    rgb=ref[:,:,::-1].astype('f')
    src=rgb[near[0],near[1]]
    rgb=rgb*(.38+.62*alpha[:,:,None])+src*(.62-.62*alpha[:,:,None])
    solid=blur((alpha>.7).astype('f'),3.)
    vis=rgb*alpha[:,:,None]+np.array([25,84,99])*(1.-alpha[:,:,None])
    cv.imwrite('work/seraph-mask.png',vis[137:1031,:,::-1].astype('uint8'))
    cv.imwrite('work/seraph.png',(alpha*255+.5).astype('uint8'))
    tex=np.concatenate([rgb,alpha[:,:,None]*255.],-1).clip(0,255).astype('uint8')
    return tex,z,alpha
if __name__=='__main__':
    tex,z,a=edges()
    np.savez_compressed('data/seraph-material.npz',texture=tex)
