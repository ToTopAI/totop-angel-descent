"""Build a native, packed Blender 5.x camera and animation layout. No scripts are run on file open.
Usage: blender -b --factory-startup -t 6 --python src/layout_build.py
"""
import os,sys,time,math
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector,Matrix,Quaternion
from math import sin,cos,pi
root=Path(__file__).resolve().parent.parent
raw=root/'work'/'bridge'
models=root/'models'
models.mkdir(exist_ok=True)
os.chdir(root)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='天使降临 · 机位与动画'
s.render.engine='BLENDER_EEVEE'
s.render.resolution_x=1080;s.render.resolution_y=1920
s.render.resolution_percentage=100
s.render.fps=24;s.render.fps_base=1
s.render.image_settings.file_format='PNG'
s.render.filepath='//预演输出/天使降临_'
s.render.film_transparent=False
s.frame_start=1;s.frame_end=672;s.frame_step=1
s.display.shading.light='FLAT';s.display.shading.color_type='TEXTURE';s.display.shading.show_object_outline=False;s.display.shading.show_specular_highlight=False;s.display.shading.background_type='WORLD'
s.eevee.taa_render_samples=12;s.eevee.taa_samples=8
s.view_settings.view_transform='Standard'
s.view_settings.look='None'
s.view_settings.exposure=-.15
s.world=bpy.data.worlds.new('云层环境')
s.world.color=(.083,.103,.127)
s['片长']='28 秒 · 24 fps · 9 × 16'
s['单位']='A 组每单位 1 米，近处羽翼按透视缩景。B 组每单位 1 千米。两组摄影棚隔开。'
s['使用说明']='时间轴第 1 帧是起点。第 571 帧切换到航拍机位。完整画面与声音请播放成片。'
s['预演范围']='材质参考、固定天空、简化飞羽和几何动画。最终光照、体积云与声音由同目录的源工程重现。'
def note(*a):print('LAYOUT',*a,flush=True)
def group(name,parent=None):
    col=bpy.data.collections.new(name)
    if parent is None:s.collection.children.link(col)
    else:parent.children.link(col)
    return col
cams=group('00   摄影机与布光')
pov=group('A     广场 · 连续仰拍')
arch=group('A1   教堂 · 立面与塔尖',pov)
flock=group('A2   鸽群 · 24 只',pov)
wing=group('A3   近景 · 巨眼与飞羽',pov)
wide=group('B     河谷 · 空中全景')
creature=group('B1   六翼 · 光环与翼骨',wide)
town=group('B2   河岸 · 城区与尖塔',wide)
env=group('C     预演环境 · 静态天幕')
pov.color_tag='COLOR_05';wide.color_tag='COLOR_02';cams.color_tag='COLOR_04';env.color_tag='COLOR_08'
PX=np.array([4100.,0.,0.])
def A(x):return np.ascontiguousarray(np.asarray(x)[...,[0,2,1]],'f')
def mat3(r,u,f,eye=False):
    x,y,z=A(r),A(u),A(f)
    return Matrix(np.stack([x,y,z if eye else -z],1).tolist()).to_quaternion()
def read(key):
    return np.load(raw/(key+'.npz'))
def newobj(name,data,g,p=False):
    ob=bpy.data.objects.new(name,data);g.objects.link(ob)
    if p:ob.location=PX
    return ob
def k(o,path,frame):
    o.keyframe_insert(data_path=path,frame=int(frame))
def vis(o,a,b):
    for frame,v in [(1,a>1),(a-1,True),(a,False),(b,False),(b+1,True)]:
        if frame<1 or frame>672:continue
        o.hide_render=v;o.hide_viewport=v
        k(o,'hide_render',frame);k(o,'hide_viewport',frame)
def mesh(name,g,xyz,idx,material=None,uv=None,near=False,smooth=True):
    v=np.ascontiguousarray(A(xyz))
    f=np.asarray(idx).reshape(-1,3)
    f=np.ascontiguousarray(f[:,[0,2,1]],dtype='i')
    me=bpy.data.meshes.new(name)
    me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*3)
    if uv is not None:
        tex=me.uv_layers.new(name='纹理位置')
        coords=np.array(uv,'f')
        coords[:,1]=1.-coords[:,1]
        tex.uv.foreach_set('vector',np.ascontiguousarray(coords[f.ravel()]).ravel())
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    me.update(calc_edges=True)
    if material:me.materials.append(material)
    ob=newobj(name,me,g,near)
    return ob
image_cache={}
def image(name):
    if name in image_cache:return image_cache[name]
    p=raw/(name+'.png') if name!='atlas' else root/'reference'/'07.png'
    tx=bpy.data.images.load(str(p),check_existing=True)
    tx.alpha_mode='STRAIGHT'
    if not tx.packed_file:tx.pack()
    tx.filepath='//Packed/'+p.name
    image_cache[name]=tx
    return tx
def material(name,col=(.3,.27,.2),tex=None,power=1.,alpha=False,metal=None,animate=None,base=(1.,1.,1.)):
    m=bpy.data.materials.new(name);m.use_nodes=True
    m.diffuse_color=(*col,1.)
    if hasattr(m,'surface_render_method'):m.surface_render_method='DITHERED'
    nodes=m.node_tree.nodes;nodes.clear()
    link=m.node_tree.links.new
    def node(id,label,x,y):
        n=nodes.new(id);n.location=(x,y);n.label=label;return n
    end=node('ShaderNodeOutputMaterial','表面',650,150)
    if tex:
        im=node('ShaderNodeTexImage','打包材质',-650,180)
        im.image=image(tex)
        im.extension='EXTEND'
    light=node('ShaderNodeEmission','预演亮度',55,180)
    light.inputs[0].default_value=(*col,1.)
    light.inputs[1].default_value=power
    if tex:
        if base!=(1.,1.,1.):
            tint=node('ShaderNodeMixRGB','颜色校正',-250,150)
            tint.blend_type='MULTIPLY'
            tint.inputs[0].default_value=1.
            tint.inputs[2].default_value=(*base,1.)
            link(im.outputs[0],tint.inputs[1]);link(tint.outputs[0],light.inputs[0])
        else:link(im.outputs[0],light.inputs[0])
    if animate:
        for f,val in animate:
            light.inputs[1].default_value=val
            k(light.inputs[1],'default_value',f)
    final=light
    if metal is not None:
        p=node('ShaderNodeBsdfPrincipled','表面反射',-240,-170)
        p.inputs['Base Color'].default_value=(*col,1.)
        p.inputs['Roughness'].default_value=metal[1];p.inputs['Metallic'].default_value=metal[0]
        if tex:link(im.outputs[0],p.inputs['Base Color'])
        mix=node('ShaderNodeMixShader','受光比例',307,120)
        mix.inputs[0].default_value=metal[2]
        link(light.outputs[0],mix.inputs[1]);link(p.outputs[0],mix.inputs[2])
        final=mix
    if alpha:
        mask=node('ShaderNodeMath','遮罩',-195,-125)
        mask.operation='GREATER_THAN';mask.inputs[1].default_value=.35
        link(im.outputs[1],mask.inputs[0])
        clear=node('ShaderNodeBsdfTransparent','透空',90,-58)
        mnode=node('ShaderNodeMixShader','裁切',390,146)
        link(mask.outputs[0],mnode.inputs[0]);link(clear.outputs[0],mnode.inputs[1]);link(final.outputs[0],mnode.inputs[2])
        final=mnode
    link(final.outputs[0],end.inputs[0])
    if tex:nodes.active=im
    return m
def keyshape(ob,name,frames,xyz):
    basis=ob.shape_key_add(name='原始姿态',from_mix=False)
    for i in range(1,len(frames)):
        key=ob.shape_key_add(name=name+' · %03d'%frames[i],from_mix=False)
        key.data.foreach_set('co',A(xyz[i]).ravel())
        key.value=0.;k(key,'value',frames[i-1])
        key.value=1.;k(key,'value',frames[i])
        if i<len(frames)-1:key.value=0.;k(key,'value',frames[i+1])
def hinged(key,g,name,material,near=False):
    data=read(key)
    idx=data['indices']
    vs=data['xyz']
    uv=data['uv'] if 'uv' in data else None
    ob=mesh(name,g,vs[0],idx,material,uv,near)
    f=data['frames']
    keyshape(ob,'姿态',f,vs)
    if near:vis(ob,193,570)
    else:vis(ob,571,672)
    return ob
def camera(a,b,name):
    data=read('cameras')
    ob=newobj(name,bpy.data.cameras.new(name),cams)
    cp=ob.data
    cp.sensor_fit='VERTICAL';cp.sensor_height=36.
    cp.show_passepartout=True;cp.passepartout_alpha=1.
    cp.clip_start=.24 if a==1 else .05
    cp.clip_end=3975. if a==1 else 2050.
    cp.display_size=1.42 if a==1 else .017
    ob.rotation_mode='QUATERNION'
    old=None
    org=data['origin'];mats=data['basis'];lens=data['f']
    for frame in range(a,b+1):
        i=frame-1
        mat=mats[i]
        q=mat3(*mat)
        if old and old.dot(q)<0:q.negate()
        old=q
        ob.location=A(org[i])+(PX if a==1 else 0.)
        ob.rotation_quaternion=q;cp.lens=36.*lens[i]
        k(ob,'location',frame);k(ob,'rotation_quaternion',frame)
        if i==a-1 or i==b-1 or lens[i]!=lens[i-1] or (i<b-1 and lens[i]!=lens[i+1]):k(cp,'lens',frame)
    mark=s.timeline_markers.new('01   走出拱廊' if a==1 else '07   六翼 · 城市全景',frame=a)
    mark.camera=ob
    return ob
cam1=camera(1,570,'A · 广场仰视')
cam2=camera(571,672,'B · 河谷航拍')
for n,f in [('02   玫瑰花窗',81),('钟响',146),('03   遮光',181),('04   巨羽',283),('05   睁眼',408),('06   目光返回',507),('撤步',531),('六翼展开',643)]:
    s.timeline_markers.new(n,frame=f)
sun=bpy.data.lights.new('日落 · 侧光',type='SUN')
sun.energy=2.13;sun.color=(1.,.833,.645);sun.angle=.194
if hasattr(sun,'use_shadow'):sun.use_shadow=False
light=newobj('日落 · 侧光',sun,cams)
light.rotation_euler=(.56,-.82,-1.28)
note('cameras')
def cathedral():
    wall=material('风化石灰岩 · 立面',(.345,.274,.213),'limestone',1.,True,animate=[(1,.78),(52,1.13),(182,1.04),(222,.39),(292,.39),(358,.63),(488,.58),(570,.59)])
    bronze=material('旧青铜',(.119,.086,.065),power=.38,metal=(.64,.39,.68))
    tr=material('塔冠 · 石工',(.178,.155,.14),power=.41,metal=(.0,.68,.63))
    column=material('拱廊阴影',(.063,.049,.044),power=.39,metal=(0.,.81,.57))
    for key,name,mat in [('nave','正门、石阶、玫瑰花窗与钟楼',wall),('tracery','塔冠 · 透雕',tr),('finial','铜十字 · 三叶端饰',bronze),('nearcol','近景 · 束柱',column)]:
        d=read(key);v=d['vertices']
        ob=mesh(name,arch,v[:,:3],d['indices'],mat,v[:,6:8] if key=='nave' else None,True)
        vis(ob,1,90 if key=='nearcol' else 570)
        note(name,len(ob.data.vertices))
def land():
    terrain=material('河谷与地貌',(.134,.175,.187),'atlas',.916)
    data=read('river');v=data['vertices']
    terrain_ob=mesh('漫滩 · 河流与低地',town,v[:,:3],data['indices'],terrain,v[:,3:5])
    vis(terrain_ob,571,672)
    d=read('wards');v=d['vertices'];idx=d['indices']
    roof=material('青灰瓦屋',(.037,.033,.031),power=.65,metal=(.0,.54,.55))
    stone=material('河岸建筑',(.207,.153,.119),power=.42,metal=(.0,.61,.67))
    trees=material('岸边林地',(.018,.046,.018),power=.6,metal=(.0,.76,.48))
    limestone=material('桥墩与塔尖',(.194,.173,.147),power=.56,metal=(.0,.54,.65))
    ob=mesh('近岸 · 屋顶、桥拱、行道树与主教堂',town,v[:,:3],idx,roof,smooth=False)
    vis(ob,571,672)
    for m in (stone,trees,limestone):ob.data.materials.append(m)
    surf=v[idx[:,0],4];kind=v[idx[:,0],5]
    n=np.where(kind>1.5,3,np.where(kind>.5,2,np.where(surf>.35,1,0))).astype('i')
    ob.data.polygons.foreach_set('material_index',n);ob.data.update()
    note('river')
def background():
    for key,name,p in [('upper_air','A · 云顶',True),('western_light','B · 河谷斜照',False)]:
        d=read(key)
        m=material(name,tex=key,power=1.08)
        ob=mesh(name,env,d['vertices'],d['indices'],m,d['uv'],near=p)
        vis(ob,1,570) if p else vis(ob,571,672)
        ob.hide_select=True
def wings():
    mat=material('六翼 · 肩羽和覆羽',(.777,.583,.334),'angel',1.27,True,animate=[(571,1.58),(587,1.84),(625,1.26),(672,1.53)])
    pin=material('六翼 · 列羽',(.614,.48,.328),'angel',1.22)
    gold=material('环 · 金色自发光',(1.,.554,.201),power=2.13)
    primary=material('眼睑 · 主飞羽',(.62,.514,.43),'quills',1.11,True,animate=[(193,.23),(226,.27),(276,.58),(357,1.28),(428,1.17),(570,1.13)])
    secondary=material('眼睑 · 小覆羽',(.681,.573,.477),'quills',1.08,True,animate=[(193,.24),(252,.41),(369,1.11),(570,1.09)])
    for key,name,m in [('host_body','六翼 · 躯干与眼斑',mat),('host_pinions','六翼 · 独立列羽',pin),('halo','光环',gold)]:
        ob=hinged(key,creature,name,m)
        note(name)
    hinged('pinions',wing,'巨眼 · 飞羽',primary,True)
    hinged('coverts',wing,'巨眼 · 覆羽',secondary,True)
    note('quills')
def eye():
    d=read('gaze')
    # Local eye frame: +Z gaze, iris plane in XY. A lens-facing hemisphere is sufficient for the contracted shot.
    bands=np.linspace(0.,pi*.50,121)
    a,phi=np.meshgrid(np.linspace(0,2*pi,225),bands)
    R=.404*1350.
    r=np.sin(phi)
    x=r*np.cos(a);y=r*np.sin(a);z=np.cos(phi)
    pos=np.stack([x,z,y],-1).reshape(-1,3)*R
    h,w=a.shape
    # The uv slope approximates the refraction of the hero close-up. The GLSL original resolves both surfaces.
    uv=np.stack([.5+x/(2*.532*1.56),.5-y/(2*.532*1.56)],-1).reshape(-1,2)
    yx=np.arange(a.size).reshape(h,w)[:-1,:-1,None,None]
    faces=(yx+np.array([[0,w,1],[1,w,w+1]])).reshape(-1,3)
    iris=material('琥珀虹膜 · 烘焙',(.7,.24,.033),'amber',1.09,False,metal=(.22,.17,.07))
    ob=mesh('眼球 · 独立视线',wing,pos,faces,iris,uv,True)
    vis(ob,392,570)
    ob.rotation_mode='QUATERNION';old=None
    # Keys vary the black opening only. Sclera and outer limbus remain unchanged.
    ob.shape_key_add(name='原始瞳孔',from_mix=False)
    keys=[]
    for y0,name in [(.347,'收缩'),(.467,'扩大')]:
        l=ob.shape_key_add(name=name,from_mix=False)
        shift=(y0-.406)*.532*np.interp(r,[0.,.216,.532,1.],[0.,1.,0.,0.])
        rw=r+shift
        pos1=np.stack([rw*np.cos(a),np.sqrt(np.clip(1.-rw*rw,0,1)),rw*np.sin(a)],-1).reshape(-1,3)*R
        l.data.foreach_set('co',A(pos1).ravel());keys.append(l)
    for frame,v in zip(d['frames'],d['pose']):
        ob.location=PX+A(v[:3])
        q=mat3(v[3:6],v[6:9],v[9:12],True)
        if old and old.dot(q)<0:q.negate()
        old=q;ob.rotation_quaternion=q
        k(ob,'location',frame);k(ob,'rotation_quaternion',frame)
        at=float(v[12])
        for i,val in enumerate([(at-.406)/(-.059),(at-.406)/(.061)]):
            keys[i].value=max(0.,min(1.,val));k(keys[i],'value',frame)
    note('oculus')
def pigeons():
    data=read('pigeons')
    par=data['vertices'];v=par[:,:3];part=par[:,3]
    limbs=np.abs(part)==1.
    inner=np.minimum(np.abs(v[:,0]),.159)*limbs
    outer=np.maximum(0.,np.abs(v[:,0])-.159)*limbs
    channels=np.zeros((7,len(v),3),'f')
    channels[0,:,0]=-part*inner
    channels[1,:,0]=-part*outer
    channels[2,:,1]=inner
    channels[3,:,1]=outer
    channels[4,:,0]=-part*outer*.318
    channels[4,:,2]=-outer*.318
    channels[5,:,1]=v[:,2]*.36*limbs
    channels[6,:,1]=.013*(part==2.)
    mat=material('鸽群 · 剪影',(.026,.023,.024),power=.54)
    poses=data['pose']
    for j in range(24):
        ob=mesh('鸽子 · %02d'%(j+1),flock,v,data['indices'],mat,near=True)
        vis(ob,126,550)
        old=None
        ob.rotation_mode='QUATERNION'
        ob.scale=(float(poses[0,j,3]),)*3
        ob.shape_key_add(name='滑翔',from_mix=False)
        keys=[]
        for ii,name in enumerate(['上臂收拢','前臂收拢','上臂扇动','前臂扇动','转腕','翼缘形变','尾羽']):
            key=ob.shape_key_add(name=name,from_mix=False)
            key.slider_min=-1.5;key.slider_max=2.25
            key.data.foreach_set('co',A(v+channels[ii]).ravel());keys.append(key)
        for frame,pose in zip(data['frames'],poses[:,j]):
            ob.location=PX+A(pose[:3])
            q=mat3(pose[4:7],pose[12:15],pose[8:11],True)
            if old and old.dot(q)<0:q.negate()
            old=q;ob.rotation_quaternion=q
            k(ob,'location',frame);k(ob,'rotation_quaternion',frame)
            time=(frame-.5)/24.
            phase,glide,u=map(float,[pose[7],pose[11],pose[15]])
            a=.12+.98*sin(phase)-.07*cos(phase);b=.19+1.115*sin(phase-.61)-.39*cos(phase)
            f0=a*(1.-glide)+glide*(.056+.1*sin(time*6.1+u))
            f1=b*(1.-glide)+glide*(.203+.14*cos(time*7.88+u))
            vals=(1.-cos(f0),1.-cos(f1),sin(f0),sin(f1),(1.-glide)*min(1.,max(0.,cos(phase)+.3)),cos(phase*.999)*(1.-glide),sin(phase-1.))
            for l,amount in zip(keys,vals):
                l.value=amount;k(l,'value',frame)
    note('24 birds')
def clean():
    # Interpolate the native trajectory samples linearly. Visibility events remain hard cuts.
    for action in bpy.data.actions:
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for c in bag.fcurves:
                        for point in c.keyframe_points:
                            point.interpolation='CONSTANT' if c.data_path.startswith('hide') else 'LINEAR'
    for scene in bpy.data.scenes:
        scene.frame_set(638);scene.camera=cam2
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active
                sp.clip_start=.093;sp.clip_end=15000.
                sp.overlay.show_overlays=False
                sp.show_gizmo=False
                sp.shading.type='SOLID';sp.shading.light='FLAT';sp.shading.color_type='TEXTURE'
                sp.shading.show_object_outline=False;sp.shading.show_specular_highlight=False
                sp.shading.background_type='WORLD'
                sp.lock_camera=False
                sp.region_3d.view_perspective='CAMERA'
                sp.region_3d.view_camera_zoom=-.5
                sp.region_3d.view_camera_offset=(0.,0.)
            if area.type=='PROPERTIES':
                try:area.spaces.active.context='OUTPUT'
                except Exception:pass
    s.sync_mode='FRAME_DROP'
    s.render.use_sequencer=False
    ed=s.sequence_editor_create()
    track=ed.strips.new_sound('天使降临 · 最终混音 48 kHz',str(root/'mix'/'mix_v02.wav'),1,1)
    track.sound.pack()
    track.sound.filepath='//Packed/mix_v02.wav'
    track.sound.use_memory_cache=True
    assert track.sound.packed_file is not None
    note('sound packed',track.sound.channels,track.sound.samplerate)
    txt=bpy.data.texts.new('先读我 · 天使降临')
    txt.write('''天使降临   /   Do Not Be Afraid

本文件是 3D 预演与构图工程，包含可编辑的两套机位、教堂、鸽群、巨眼、河谷与六翼。
从第 1 帧播放，第 571 帧转入空中远景。打开时停在六翼已经展开的第 638 帧。
按数字键盘 0 进入或离开相机视图。预设是快速贴图预览，建议用 F12 查看带遮罩的效果。
要单独看某个对象，可在大纲视图选中它并按数字键盘的小数点定位。
两组模型使用不同的比例和原点。项目按镜头划分空间，羽毛与墙体为面向机位的材质投射模型。
机位剪辑使用时间轴标记。飞羽、六翼和环的运动已采样为形态键，鸽群有单独的变换和扑翼曲线。
轻量预演用定帧天空、简化羽材和眼球近似折射，未加入动态散射、胶片调色与后期光效。
声音已打包进序列编辑器。空格可试听，F12 渲染当前相机。
最终效果请看 MP4。完整的自定义 OpenGL 渲染源、体积云、虹膜曲面着色器、音频分轨与制作说明另附。
''')
    note('images',[(i.name,bool(i.packed_file)) for i in bpy.data.images if i.type=='IMAGE'])
    note('scene',len(bpy.data.objects),'objects',sum(len(me.vertices) for me in bpy.data.meshes),'vertices')
def run():
    cathedral()
    background()
    wings()
    eye()
    land()
    pigeons()
    clean()
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(models/'天使降临_三维预演.blend'),compress=True,relative_remap=False)
    note('saved')
run()