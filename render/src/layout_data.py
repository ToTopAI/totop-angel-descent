"""Capture animated mesh positions from the production vertex programs for an offline Blender layout."""
from movie import Render
from camera import look,axes
import numpy as np, cv2 as cv
from pathlib import Path
import moderngl as gl, time
out=Path('work/bridge');out.mkdir(parents=True,exist_ok=True)
def file(key,**data):
    print('write',key,*[f'{k}={v.shape}' for k,v in data.items()],flush=True)
    np.savez(out/(key+'.npz'),**data)
def grid(count,H,W):
    a=np.arange(count*H*W).reshape(count,H,W)[:,:-1,:-1,None,None]
    return np.int32(a+np.array([[0,W,1],[1,W,W+1]])).reshape(-1,3)
def px(name,a):
    if a.ndim==3:a=a[:,:,[2,1,0,3]] if a.shape[2]==4 else a[:,:,::-1]
    cv.imwrite(str(out/(name+'.png')),a)
def toCity(x):
    return np.asarray(x)@np.array([[1,0,0],[0,.957571,-.288198],[0,.288198,.957571]],'f')+np.array([0.,.48,0.],'f')
def toStreet(x):
    return (np.asarray(x)@np.array([[1,0,0],[0,.052336,-.99863],[0,.99863,.052336]],'f'))*1350.
def timed(frames):
    return (np.array(frames)-.5)/24.
def camera():
    frames=np.arange(1,673)
    rigs=[look(t)for t in timed(frames)]
    file('cameras',origin=np.array([x[0] for x in rigs]),basis=np.array([x[1]for x in rigs]),f=np.array([x[2] for x in rigs]),frames=frames)
def xyz(r,key,features):
    pr,ar,v,i=r.objects[key]
    return np.frombuffer(v.read(),'f').reshape(-1,features),np.frombuffer(i.read(),'i').reshape(-1,3)
def tf(r,source,buf,fmt,attrs,outvar,count,stride,params):
    r.scene.use()
    p=r.c.program(vertex_shader=source,varyings=outvar)
    vao=r.c.vertex_array(p,[(buf,fmt,*attrs)] if buf is not None else [])
    dest=r.c.buffer(reserve=count*stride*4)
    frames=[]
    for f in params:
        r.use((f-.5)/24.)
        r.vars(p)
        vao.transform(dest,mode=gl.POINTS,vertices=count)
        frames.append(np.frombuffer(dest.read(),dtype='f').reshape(-1,stride))
    dest.release();vao.release();p.release()
    return np.stack(frames)
def anatomy(r):
    import tracery
    tex=np.load('data/nave.npz')['texture']
    tex[:191,325:448,3]=0
    tracery.material(tex)
    px('limestone',tex)
    for key,n in [('nave',8),('finial',7),('tracery',9),('nearcol',8),('river',8),('wards',8)]:
        v,f=xyz(r,key,n)
        if key=='river':
            f=f[(v[f,5].mean(1)>.23)]
        if key=='nave':
            h,w=tex.shape[:2]
            i=np.int32(v[:,6:]*[w,h]);a=tex[i[:,1].clip(0,h-1),i[:,0].clip(0,w-1),3]
            f=f[a[f].sum(1)>2]
        file(key,vertices=v,indices=f)
    for key,n in [('pigeons',4)]:
        v,f=xyz(r,key,n)
        frames=np.arange(126,552)
        pose=np.stack([r.flock.frames(t) for t in timed(frames)])
        file(key,vertices=v,indices=f,frames=frames,pose=pose)
    px('angel',np.load('data/seraph.npz')['texture'])
    frames=np.array([571,582,595,607,619,631,644,657,672])
    for key in ['host_body','host_pinions']:
        v,i=xyz(r,key,8)
        if key=='host_pinions':
            x=v.reshape(-1,17,7,8)[:,1:16:2,1:6:2,:]
            i=grid(*x.shape[:3])
            v=x.reshape(-1,8)
        buf=r.c.buffer(v.tobytes())
        poses=tf(r,r.glsl('host.vert'),buf,'3f 8x 3f',['P','vane'],['loc'],len(v),3,frames)
        pos=toCity(poses)
        file(key,frames=frames,xyz=pos,uv=v[:,3:5],indices=i)
        buf.release()
    u=timed(frames)-23.75
    origin=np.stack([-1.52+3.11*u/4.25,154.6+3.4*np.sin(u*.733-.63)+8.7*u/4.25,u*0+1141.],-1)
    rad=174.4+1.73*np.sin(.845*u)
    # The ring is behind the wing roots. Compensation for the added depth holds its field of view.
    a,d=np.meshgrid(np.linspace(0,2*np.pi,513),np.linspace(0,2*np.pi,11))
    a=a[None,...];d=d[None,...]
    m=rad[:,None,None]+np.sin(d)*.728
    halo=np.stack([m*np.cos(a),m*np.sin(a)/1.044,np.cos(d)*.728+0*m],-1)
    halo=(halo+origin[:,None,None,:])*(1278./1141.)
    file('halo',frames=frames,xyz=toCity(halo.reshape(len(frames),-1,3)).astype('f'),indices=grid(1,*a.shape[1:]))
def lower(r):
    frames=np.unique(np.r_[180:384:14,384:483:6,483:571:11,570])
    # Reduced preview grid, sampled on the original independent primaries and coverts.
    for key,shader,attrs,fmt,n in [
            ('pinions','remex',['param'],'3f',3),
            ('coverts','covert',['coord','position','profile'],'3f 4f 4f',11)]:
        v,f=xyz(r,key,n)
        if key=='pinions':
            v=v.reshape(8,-1,319,n)[:,0,::3,:]
            steps=np.unique(np.r_[np.linspace(-1.014,1.014,25),np.linspace(-.066,.066,7)]).astype('f')
            v=np.repeat(v[:,None,:,:],len(steps),1).copy()
            v[:,:,:,1]=steps[None,:,None]
        else:
            v=v.reshape(8,-1,165,n)[:,3:-3:2,::2,:]
        idx=grid(*v.shape[:3])
        uv=np.stack([(v[...,0]+.45)/.9 if key=='pinions' else v[...,0],(v[...,1]+1.05)/2.1],-1)
        uv[...,1]=(uv[...,1]+np.arange(8)[:,None,None])/8.
        v=v.reshape(-1,n)
        buf=r.c.buffer(v.tobytes())
        poses=tf(r,r.glsl(shader+'.vert'),buf,fmt,attrs,['loc'],len(v),3,frames)
        file(key,frames=frames,xyz=toStreet(poses),indices=idx,uv=uv.reshape(-1,2).astype('f'))
        buf.release()
    # Corneal motion is separate from the rotating aperture.
    vs='#version 450 core\n'+r.src+'\n'+Path('shaders/wingmath.glsl').read_text()+'''
out vec3 anchor;
out vec3 baseX;
out vec3 baseY;
out vec3 axisZ;
out float dilation;
void main(){
 vec3 c=eyeCore();
 vec3 axis=normalize(normalize(-c)+vec3(watch(),0.));
 vec3 ex=normalize(cross(axis,vec3(0,1,0)));
 vec3 ey=cross(ex,axis);
 baseX=toWorld(ex);baseY=toWorld(ey);axisZ=toWorld(axis);
 anchor=toWorld(c)*1350.;dilation=pupilSize();
 gl_Position=vec4(0,0,0,1);
}
'''
    frames=np.arange(380,571)
    pose=tf(r,vs,None,None,None,['anchor','baseX','baseY','axisZ','dilation'],1,13,frames).reshape(-1,13)
    file('gaze',frames=frames,pose=pose)
def material(r,frag,vs,size,values,tx):
    f=r.c.program(vertex_shader=vs,fragment_shader=frag)
    vao=r.c.vertex_array(f,[])
    img,fbo=r.target(*size,dtype='f2')
    fbo.use()
    fbo.clear(0.,0.,0.,0.)
    r.alpha(False);r.vars(f,values,tx)
    vao.render(gl.TRIANGLES,vertices=3)
    col=np.frombuffer(fbo.read(components=4,dtype='f2'),'float16').reshape(size[1],size[0],4).astype('f')
    col=np.nan_to_num(col,nan=.0,posinf=1.,neginf=.0)
    z=col[:,:,:3].clip(0,5.)
    z=np.where(z>.486,1.006-.52*np.exp(-(z-.486)*1.93),z)
    col[:,:,:3]=z.clip(.0,1.)**.454545
    fbo.release();img.release();vao.release();f.release()
    return np.uint8(255*col.clip(.0,1.)+.5)
def bake(r):
    r.use(22.8)
    fs=r.glsl('oculus.frag').split('void main(){')[0]+'''
void main(){
 vec2 st=(uv*2.-1.)*1.56;float ra=length(st);
 float d=ra+.006*(fbm2(st*21.)-.5);
 vec3 p=irisPigment(st,ra,.406);
 vec3 whitePart=vec3(.24,.203,.151)*(.77+.55*fbm2(st*7.1))*(.5+.5*smoothstep(.98,1.31,ra));
 p=mix(p,whitePart,smoothstep(.984,1.017,d));
 p*=.83+.56*smoothstep(-.65,.97,-st.y);
 p+=vec3(.36,.132,.041)*pow(sat(.02-st.y),2.24)*smoothstep(.48,.91,ra)*inv(.9,1.,ra);
 p=mix(vec3(.003),p,smoothstep(.398,.414,d));
 p+=vec3(.71,.54,.43)*gel(st,vec2(.263,.173),vec2(.081,.081))*(.67+1.2*fbm2(st*44.));
 p+=vec3(.129,.128,.124)*gel(st,vec2(.183,.193),vec2(.18,.14));
 frag=vec4(p+.017,1.);
}
'''
    a=material(r,fs,r.glsl('plane.vert'),(1600,1600),{},dict(tile=r.sky.volume,irisPhoto=r.plume.iris))
    # Top-left image orientation.
    px('amber',a[::-1])
    vs=r.glsl('plane.vert')
    fs=r.glsl('remex.frag')
    for sub in ['in vec3 eyeDir;','in vec3 secondary;','in vec3 loc;','in vec4 ax;']:
        fs=fs.replace(sub,sub.replace('in ',''))
    init='''
in vec2 uv;
void main(){
 float bands[8]=float[8](5.,4.,3.,-3.,2.,-2.,1.,-1.);
 float si=bands[clamp(int(floor(uv.y*8.)),0,7)];
 float x0=uv.x*.9-.45;float rf=fract(uv.y*8.)*2.1-1.05;
 float dir=sign(si);
 loc=vec3(x0,dir*(.187+abs(si)*.038)+x0*.46+rf*.109,.85);
 ax=vec4(x0+.089,rf,si,.094);eyeDir=normalize(loc);
 secondary=vec3(0.);
'''
    fs=fs.replace('void main(){',init)
    a=material(r,fs,vs,(2048,2048),{},dict(tile=r.sky.volume,quartz=r.plume.quartz))
    px('quills',a)
def sky_bake():
    r=Render(864,1536,2,['plume','iron','glass','church','flock','tracery','dust'])
    for key,ts,f,pitch in [('upper_air',18.76,.476,71.5),('western_light',25.62,.968,16.89)]:
        r.use(ts)
        pos=r.pos;cam=axes(pitch,0.,0.)
        r.globals.update(rt=tuple(cam[0]),up=tuple(cam[1]),fw=tuple(cam[2]),lens=f)
        r.scene.use();r.scene.clear(.01,.01,.02,1.);r.alpha(False)
        r.sky.back();r.sky.front()
        if r.aerial:
            r.scene.use();r.alpha(True)
            r.c.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
            r.plane('shelf',tex={'tile':r.sky.volume})
            r.plane('crepuscular',tex={'tile':r.sky.volume})
            r.alpha(False)
        r.resolve(r.base)
        px(key,r.read())
        # Shadow-free backcloth in the Blender layout. Full motion stays in the production volume.
        d=1498. if r.aerial else 3095.
        uv=np.array([[0.,0.],[1.,0.],[0.,1.],[1.,1.]],'f')
        xyz=pos+np.column_stack([(.5625/f)*(uv[:,0]-.5),(.5-uv[:,1])/f,np.ones(4)])@cam*d
        file(key,vertices=xyz.astype('f'),uv=uv,indices=grid(1,2,2))
if __name__=='__main__':
    camera()
    r=Render(64,114,1)
    anatomy(r);lower(r);bake(r)
    print('mesh capture',r.c.error,flush=True)
    sky_bake()