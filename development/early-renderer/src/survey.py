"""Lens/scene survey. Work files drive measured relief geometry and occlusion; no frame synthesis."""
from pathlib import Path
import cv2 as cv, numpy as np, onnxruntime as ort, time, json
from scipy.ndimage import gaussian_filter
cv.setNumThreads(4)
d=Path('data')
start=time.perf_counter()
opts=ort.SessionOptions()
opts.intra_op_num_threads=10
opts.inter_op_num_threads=1
def depth():
    sess=ort.InferenceSession('work/depth.onnx',sess_options=opts,providers=['CPUExecutionProvider'])
    for stem in ['01','02','03','07','07b']:
        c=cv.imread('reference/'+stem+'.png')
        h,w=c.shape[:2]; w1=518; h1=round(w1/w*h/14)*14
        t=cv.resize(c,(w1,h1),interpolation=cv.INTER_AREA)[:,:,::-1].astype('f')/255
        t=(t-np.array([.485,.456,.406],'f'))/np.array([.229,.224,.225],'f')
        z=sess.run(None,{'pixel_values':np.stack([t,t[:,::-1]]).transpose(0,3,1,2).copy()})[0]
        z=(z[0]+z[1,:,::-1])*.5
        z=cv.resize(z,(w,h),interpolation=cv.INTER_CUBIC)
        print('relative depth',stem,np.percentile(z,[0,10,40,75,90,100]),'t',time.perf_counter()-start,flush=True)
        np.save(d/('relief'+stem+'.npy'),z.astype('f'))
        cv.imwrite('work/relief'+stem+'.jpg',cv.applyColorMap(cv.resize((np.clip((z-z.min())/(z.max()-z.min()),0,1)*255).astype('uint8'),(396,704)),cv.COLORMAP_MAGMA))
def pair(a,b):
    cv.setRNGSeed(6)
    m,n=(cv.imread('reference/%02d.png'%i,0) for i in [a,b])
    s=cv.SIFT_create(nfeatures=12000,contrastThreshold=.012)
    kp1,d1=s.detectAndCompute(m,None); kp2,d2=s.detectAndCompute(n,None)
    found=cv.BFMatcher().knnMatch(d1,d2,k=2)
    matches=[i for i,j in found if i.distance<.8*j.distance]
    A=np.float32([kp1[m.queryIdx].pt for m in matches])
    B=np.float32([kp2[m.trainIdx].pt for m in matches])
    H,mask=cv.findHomography(A,B,cv.USAC_MAGSAC,4)
    mask=mask.ravel()>0
    print('SIFT',a,b,len(matches),sum(mask))
    print(H)
    points=np.float32([[x,y] for x in [0,230,463,700,926] for y in [0,100,250,450,700,1000,1400,1647]])
    pred=cv.perspectiveTransform(points[None],H)[0]
    print(np.round(pred).astype(int).reshape((-1,8,2)))
    np.savez(d/('tie%d%d.npz'%(a,b)),src=A[mask],dst=B[mask],H=H)
for a,b in [(1,2),(2,3),(3,4),(4,6),(6,5)]:pair(a,b)
depth()