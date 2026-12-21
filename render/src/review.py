"""Extract contact sheets, motion strips, and temporal diagnostics from the encoded movie."""
from pathlib import Path
import argparse, sys,os,subprocess as sp, numpy as np, cv2 as cv, json
cv.setNumThreads(4)
p=argparse.ArgumentParser()
p.add_argument('video')
p.add_argument('out')
p.add_argument('--bench',default='video_workbench.py')
p.add_argument('--teaser',action='store_true')
p.add_argument('--flow-only',action='store_true')
a=p.parse_args()
if not Path(a.bench).is_file():a.flow_only=True
out=Path(a.out);out.mkdir(exist_ok=True,parents=True)
video=str(a.video)
shots=[(.97,1.86),(4.26,2.31),(6.36,1.8),(8.16,1.66),(11.84,2.23),(15.01,2.35),(17.71,2.77),(19.81,2.01),(21.53,.65),(22.13,1.06),(23.75,.46),(25.88,3.98)]
if a.teaser:shots=[(.63,1.23),(1.71,1.77),(3.15,1.41),(4.031,.71),(4.64,.76),(6.25,.48),(8.072,3.58)]
def bench(job,name,extra):
    path=out/(name+'.jpg')
    cmd=[sys.executable,str(a.bench),job,video,str(path)]+extra
    sp.run(cmd,check=True,stdout=sp.DEVNULL)
    print(name,flush=True)
if not a.flow_only:
    bench('sheet','contact',['--frames','24','--columns','6'])
    for t,w in shots:
        bench('strip','strip_%05.2f'%t,['--center',str(t),'--window',str(w),'--frames','9','--columns','3'])
vid=cv.VideoCapture(video)
if not vid.isOpened():raise OSError(video)
prev=None; flow=[];screens=[]
fps=vid.get(cv.CAP_PROP_FPS)
stills=({0,4,12,21,29,35,43,53,61,70,79,88,91,95,97,99,103,111,127,147,149,150,151,159,173,189,210,224,234,239} if a.teaser else
        {0,12,32,60,94,115,141,158,189,212,247,270,300,330,367,396,414,438,455,475,508,518,527,558,569,570,588,614,641,671})
for n in range(int(1e5)):
    ok,frame=vid.read()
    if not ok:break
    H,W=frame.shape[:2]
    reduced=cv.resize(frame,(270,480),interpolation=cv.INTER_AREA)
    a0=cv.cvtColor(reduced,cv.COLOR_BGR2GRAY)
    edge=[a0[0],a0[-1],a0[:,0],a0[:,-1]]
    feat={'frame':n,'s':round(n/fps,4),'luma':round(float(a0.mean()),3),'std':round(float(a0.std()),3),'min_border':round(float(min(e.mean() for e in edge)),2),'dark':round(float((a0<7).mean()),5),'clip':round(float((a0>250).mean()),5)}
    if prev is not None:
        diff=cv.absdiff(prev,a0)
        feat.update(delta=round(float(diff.mean()),4),p95=float(np.percentile(diff,95)))
    else:feat.update(delta=0.,p95=0.)
    flow.append(feat)
    prev=a0
    if n in stills:
        reduced=cv.resize(reduced,(198,352),interpolation=cv.INTER_AREA)
        m=cv.copyMakeBorder(reduced,0,20,0,0,cv.BORDER_CONSTANT,value=(20,20,20))
        cv.putText(m,'%04d     %.2f s'%(n,n/fps),(6,367),cv.FONT_HERSHEY_SIMPLEX,.372,(216,230,235),1,cv.LINE_AA)
        screens.append(m)
vid.release()
(out/'frame-check.json').write_text(json.dumps(flow,indent=1))
delta=np.array([f['delta'] for f in flow])
worst=np.argsort(delta)[::-1][:11]
print('frames',len(flow),'cut_indices',worst,'max delta',delta[worst],'repeats',sum(delta[1:]<=.05),'min luma',min(f['luma'] for f in flow),flush=True)
if len(screens)==30:
    cv.imwrite(str(out/'reel.jpg'),np.vstack([np.hstack(screens[i:i+6])for i in range(0,30,6)]),[cv.IMWRITE_JPEG_QUALITY,95])
