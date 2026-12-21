"""Theatrical sample renderer. Run from project root with the project's Python."""
import sys,os, argparse, json, time, pathlib, importlib
from pathlib import Path
import numpy as np, cv2 as cv
import moderngl as gl
from camera import *
root=Path(__file__).resolve().parent.parent
os.chdir(root)
cv.setNumThreads(3)
class Render:
    def __init__(self,w,h,q=0,loads=None):
        self.q=q
        self.width=w;self.height=h
        self.c=c=gl.create_standalone_context(require=450)
        print(c.info['GL_VERSION'],c.info['GL_RENDERER'],w,h,q,flush=True)
        self.load=set(loads or [])
        self.shaders={};self.tris={};self.objects={}
        self.src=Path('shaders/common.glsl').read_text()
        self.fullres=(w,h)
        self.base,self.scene=self.target(w,h,depth=True)
        self.final,self.output=self.target(w,h,dtype='f1')
        self.stage=[]
        self.globals={}
        for member in ['sky','plume','city','tracery','iron','flock','dust','glass','finish']:
            if Path('src',member+'.py').exists() and member not in self.load:
                m=importlib.import_module(member)
                setattr(self,member,m.Pass(self));print('loaded',member,flush=True)
        if 'church' not in self.load:
            obj=np.load('data/nave.npz')
            mat=obj['texture']
            if hasattr(self,'iron'):
                # Bronze is an independent object over the tip of the stone finial.
                mat[:191,325:448,3]=0
            if hasattr(self,'tracery'):
                import tracery
                tracery.material(mat)
            self.wall=self.tex(mat,mip=True)
            self.mesh('nave','nave',obj['vertices'],'3f 3f 2f',('P','N','tc'),obj['indices'])
    def target(self,w,h,dtype='f2',depth=False,n=4):
        tex=self.c.texture((w,h),n,dtype=dtype)
        tex.repeat_x=tex.repeat_y=False
        dep=self.c.depth_renderbuffer((w,h)) if depth else None
        fbo=self.c.framebuffer([tex],depth_attachment=dep)
        return tex,fbo
    def tex(self,arr,mip=False,wrap=False):
        h,w=arr.shape[:2]
        channels=arr.shape[2] if arr.ndim>2 else 1
        typ={'float16':'f2','float32':'f4','uint8':'f1'}[str(arr.dtype)]
        dest=self.c.texture((w,h),channels,arr.tobytes(),alignment=1,dtype=typ)
        dest.repeat_x=dest.repeat_y=wrap
        if mip:
            dest.build_mipmaps()
            dest.anisotropy=8.
        return dest
    def glsl(self,name):
        s=Path('shaders',name).read_text(encoding='utf8')
        import re
        s=re.sub(r'#include "([^"]+)"',lambda m:Path('shaders',m.group(1)).read_text(encoding='utf8'),s)
        return '#version 450 core\n'+self.src+'\n'+s
    def shader(self,name,vert='plane'):
        key=(name,vert)
        if key not in self.shaders:
            vs=self.glsl(vert+'.vert')
            ps=self.glsl(name+'.frag')
            self.shaders[key]=self.c.program(vertex_shader=vs,fragment_shader=ps)
        return self.shaders[key]
    def vars(self,p,params=None,textures=None):
        for name,v in self.globals.items():
            if name in p: p[name].value=v
        if params:
            for name,v in params.items():
                if name in p:
                    if isinstance(v,np.ndarray):p[name].write(v.astype('f').tobytes())
                    else:p[name].value=v
        if textures:
            for i,(name,tx) in enumerate(textures.items()):
                if name in p and tx is not None:
                    tx.use(i)
                    p[name].value=i
    def plane(self,name,params=None,tex=None):
        s=self.shader(name)
        if name not in self.tris:self.tris[name]=self.c.vertex_array(s,[])
        self.vars(s,params,tex)
        self.tris[name].render(mode=gl.TRIANGLES,vertices=3)
    def mesh(self,alias,name,dat,fmt,attrs,idx=None,vert=None,extra=None):
        pr=self.shader(name,vert or name)
        vx=self.c.buffer(dat.astype('f').tobytes())
        ibo=self.c.buffer(idx.astype('i').tobytes()) if idx is not None else None
        ar=self.c.vertex_array(pr,[(vx,fmt,*attrs)]+(extra or []),ibo)
        self.objects[alias]=(pr,ar,vx,ibo)
        return ar
    def draw(self,name,params=None,tex=None,instances=1):
        pr,ar,*_=self.objects[name]
        self.vars(pr,params,tex)
        ar.render(gl.TRIANGLES,instances=instances)
    def alpha(self,on=True,depth=False):
        self.c.enable_only((gl.BLEND if on else 0)|(gl.DEPTH_TEST if depth else 0))
        self.c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.c.depth_func='<='
    def use(self,t,jitter=(0.,0.),hero=None):
        self.t=t
        self.aerial=hero if hero!=None else t>=23.75
        pos,cam,f=look(t,self.aerial)
        self.cam=cam;self.pos=pos
        self.globals=dict(T=t,U=t-23.75,res=self.fullres,jitter=jitter,rt=tuple(cam[0]),up=tuple(cam[1]),fw=tuple(cam[2]),lens=f,cp=tuple(pos),aerial=int(self.aerial),q=self.q,scale=self.height/1920.)
    def frame(self,t,jitter=(0.,0.),hero=None):
        self.use(t,jitter,hero)
        self.scene.use()
        self.scene.clear(.01,.01,.02,1.)
        self.alpha(False)
        if hasattr(self,'sky'):self.sky.back()
        else:self.plane('env')
        if self.aerial:
            if hasattr(self,'city'):self.city.distant()
            if hasattr(self,'sky'):self.sky.front()
            if hasattr(self,'city'):self.city.near()
        else:
            if hasattr(self,'plume'): self.plume.render()
            if hasattr(self,'sky'):self.sky.front()
            self.scene.use()
            self.alpha(True,True)
            if 'nave' in self.objects:self.draw('nave',tex={'wall':self.wall})
            if hasattr(self,'tracery'):self.tracery.render()
            if hasattr(self,'iron'):self.iron.render()
            if hasattr(self,'flock'):self.flock.render()
            if hasattr(self,'dust'):self.dust.render()
            if hasattr(self,'glass'):self.glass.render()
        self.alpha(False)
    def resolve(self,src):
        if hasattr(self,'finish'):self.finish.render(src)
        else:
            self.output.use()
            self.plane('show',tex={'color':src})
    def read(self):
        b=self.output.read(components=3,alignment=1)
        return np.frombuffer(b,'uint8').reshape(self.height,self.width,3)[::-1]
    def get(self,t):
        self.frame(t)
        self.resolve(self.base)
        return self.read()
def args():
    a=argparse.ArgumentParser()
    a.add_argument('-w','--width',type=int,default=450)
    a.add_argument('-q',type=int,default=0)
    a.add_argument('--times',type=float,nargs='+',default=[.1,2.1,4.25,5.1,6.8,10.,12.,16.,18.8,21.9,24.,27.])
    a.add_argument('--path',default='work/test')
    a.add_argument('--skip',nargs='*',default=[])
    a.add_argument('--cols',type=int,default=4)
    a.add_argument('--tw',type=int,default=340)
    return a.parse_args()
if __name__=='__main__':
    a=args(); W=a.width; H=round(W*16/9)
    out=Path(a.path);out.mkdir(parents=True,exist_ok=True)
    st=time.perf_counter()
    r=Render(W,H,a.q,a.skip)
    print('init',time.perf_counter()-st,flush=True)
    pages=[]
    for i,t in enumerate(a.times):
        st=time.perf_counter()
        buf=r.get(t).copy()[:,:,::-1].copy()
        cv.imwrite(str(out/('%.3f.png'%t)),buf,[cv.IMWRITE_PNG_COMPRESSION,2])
        small=cv.resize(buf,(a.tw,round(a.tw*16/9)),interpolation=cv.INTER_AREA)
        small=cv.copyMakeBorder(small,0,25,0,0,cv.BORDER_CONSTANT,value=(20,20,20))
        cv.putText(small,'%.3fs'%t,(7,len(small)-6),cv.FONT_HERSHEY_SIMPLEX,.49,(178,212,248),1,cv.LINE_AA)
        pages.append(small)
        print(t,round(time.perf_counter()-st,3),round(float(buf.mean()),2),flush=True)
    cols=min(a.cols,len(pages))
    while len(pages)%cols:pages.append(np.zeros_like(pages[0]))
    sheet=np.concatenate([np.concatenate(pages[i:i+cols],axis=1)for i in range(0,len(pages),cols)])
    cv.imwrite(str(out/'overview.jpg'),sheet,[cv.IMWRITE_JPEG_QUALITY,94])
