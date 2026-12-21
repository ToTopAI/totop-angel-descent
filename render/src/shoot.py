"""Render deterministic frames with spatial/temporal sampling, directly into a local encoder.
Example: .venv/Scripts/python src/shoot.py -w 540 -q 1 -n 4 -o renders/picture.mp4
"""
from movie import Render
from camera import step
import numpy as np,moderngl as gl,cv2 as cv
import sys,time,argparse,subprocess as sp,json,hashlib,os
from pathlib import Path
fps=24
length=28*fps
def offsets(n):
    if n==1:return [(0,0,0)]
    # Stratification in all three dimensions, ordered to avoid shearing a fast tilt.
    rng=np.random.default_rng(75431+n)
    j=(np.arange(n)+.5)/n-.5
    best=0.;ans=None
    for _ in range(2048):
        y=rng.permutation(j);x=rng.permutation(j)
        sq=(x[:,None]-x)**2+(y[:,None]-y)**2+np.eye(n)
        rank=np.min(sq)**.42/(.82+abs(np.mean(x*j))+.78*abs(np.mean(y*j)))
        if rank>best:
            best=rank;ans=np.stack([x,y,j],axis=-1)
    return ans.tolist()
class Camera:
    def __init__(self,w,q,n,duration=.52,precision=False,skip=None):
        self.seq=offsets(n)
        self.duration=duration
        self.width=w;self.height=round(w*16/9)
        self.r=r=Render(w,self.height,q,skip)
        self.accum,self.accumulator=r.target(w,self.height,dtype='f4')
        self.high=precision
        self.yield_ratio=0.
        if precision:r.final,r.output=r.target(w,self.height,dtype='f2')
    def sample(self,i):
        r=self.r
        t=(i+.5)/fps
        n=len(self.seq)
        if n>1:
            self.accumulator.use()
            self.accumulator.clear()
            for x,y,dt in self.seq:
                sec=t+dt*self.duration/fps
                job=time.perf_counter()
                r.frame(sec,(x,y),hero=i>=570)
                self.accumulator.use()
                r.alpha(True)
                r.c.blend_func=gl.ONE,gl.ONE
                r.plane('add',params={'contribution':1./n},tex={'sampleFrame':r.base})
                if self.yield_ratio>0:
                    r.c.finish()
                    duration=time.perf_counter()-job
                    time.sleep(max(.001,min(.65,duration*self.yield_ratio)))
            r.alpha(False)
            r.use(t)
            r.resolve(self.accum)
        else:
            r.frame(t)
            r.resolve(r.base)
        if self.high:
            v=r.output.read(components=3,alignment=1,dtype='f2')
            a=np.frombuffer(v,'float16').reshape(self.height,self.width,3)
            return np.ascontiguousarray(np.uint16(np.float32(a[::-1])*65535.+.5))
        return np.ascontiguousarray(r.read())
def encode(a,c,path):
    codec='yuv444p10le' if a.ten else 'yuv420p'
    inCodec='rgb48le' if a.ten else 'rgb24'
    cmd=[str(Path('bin/ffmpeg.exe').absolute() if Path('bin/ffmpeg.exe').exists() else 'ffmpeg'),'-v','error','-hide_banner','-y',
            '-f','rawvideo','-pix_fmt',inCodec,'-s',str(c.width)+'x'+str(c.height),
            '-r',str(fps),'-i','pipe:0','-an','-map_metadata','-1','-vf',
            'scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int,format='+codec+',setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
            '-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
            '-pix_fmt',codec,'-c:v','libx264','-preset',a.preset,'-crf',str(a.crf),'-threads','12','-g','48',
            '-movflags','+faststart','-metadata','title=天使降临 | Do Not Be Afraid',str(path)]
    return sp.Popen(cmd,stdin=sp.PIPE),cmd
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('-w','--width',type=int,default=540)
    p.add_argument('-n','--samples',type=int,default=3)
    p.add_argument('--shutter',type=float,default=.54)
    p.add_argument('-q',type=int,default=1)
    p.add_argument('--idle',type=float,default=0.,help="Seconds to yield the graphics card between exposures")
    p.add_argument('--pace',action='store_true',help="Yield to other applications between frames on a warm laptop")
    p.add_argument('--begin',type=int,default=0)
    p.add_argument('--end',type=int,default=length)
    p.add_argument('--stills',type=int,nargs='+',default=[])
    p.add_argument('--skip',nargs='*',default=[])
    p.add_argument('--ten',action='store_true')
    p.add_argument('--crf',type=float,default=15.)
    p.add_argument('--preset',default='medium')
    p.add_argument('-o','--out',default='renders/assembly-video.mp4')
    a=p.parse_args()
    output=Path(a.out)
    output.parent.mkdir(exist_ok=True,parents=True)
    scratch=output.with_name(output.stem+'.building'+output.suffix)
    start=time.monotonic()
    c=Camera(a.width,a.q,a.samples,a.shutter,a.ten,a.skip)
    if a.stills:
        output.mkdir(exist_ok=True,parents=True)
        for i in a.stills:
            before=time.monotonic()
            frame=c.sample(i)
            cv.imwrite(str(output/('%04d.png'%i)),frame[:,:,::-1],[cv.IMWRITE_PNG_COMPRESSION,2])
            print('exposure',i,'s',round(time.monotonic()-before,3),flush=True)
        sys.exit(0)
    process,cmd=encode(a,c,scratch)
    info=dict(command=sys.argv,encoder=cmd,jitter=c.seq,display=[c.width,c.height],time_start_s=a.begin/fps,total=a.end-a.begin,driver=c.r.c.info['GL_RENDERER'])
    output.with_suffix('.build.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
    next_check=0.
    warm=0
    if a.pace:c.yield_ratio=.90
    info['pacing']='subsample' if a.pace else 'unrestricted'
    info['capture_revision']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    try:
        for i in range(a.begin,a.end):
            before=time.monotonic()
            frame=c.sample(i)
            process.stdin.write(memoryview(frame))
            if a.idle>0 and i>=83:
                time.sleep(a.idle)
            if a.pace:
                now=time.monotonic()
                if now>=next_check:
                    try:
                        check=sp.run(['nvidia-smi','--query-gpu=temperature.gpu','--format=csv,noheader,nounits'],capture_output=True,timeout=2,creationflags=getattr(sp,'CREATE_NO_WINDOW',0))
                        warm=int(check.stdout.splitlines()[0])
                        next_check=now+8
                    except Exception:
                        next_check=now+120
                        warm=0
                # Limit burst length on thermally constrained laptops without changing
                # the hardware or reducing the number of spatial / temporal samples.
                c.yield_ratio=.69 if warm<76 else (.84 if warm<81 else (1.04 if warm<84 else 1.29))
                if warm>88:time.sleep(2.)
            if i==a.begin or (i+1)%12==0:
                dur=time.monotonic()-start
                rate=(i+1-a.begin)/dur
                print('film %4d/%d | t %.3f | %.1fs | %.2f fps | eta %.1fs'% (i+1,a.end,i/fps,dur,rate,(a.end-i-1)/rate),flush=True)
    finally:
        process.stdin.close()
        rc=process.wait()
    if rc!=0:raise RuntimeError('Encoder failed. Existing movie has not been changed.')
    scratch.replace(output)
    info['elapsed']=time.monotonic()-start
    with output.open('rb') as stream:info['sha256']=hashlib.file_digest(stream,'sha256').hexdigest()
    output.with_suffix('.build.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8')
    print('COMPLETE',output,info['elapsed'],info['sha256'],flush=True)
