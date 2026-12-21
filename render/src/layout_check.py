"""Smoke-test packed geometry and camera cuts, with optional CPU renders of the layout only."""
from pathlib import Path
import os,sys,json,bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
root=Path(__file__).resolve().parent.parent
os.chdir(root)
s=bpy.context.scene
rdir=root/'review'/'layout';rdir.mkdir(parents=True,exist_ok=True)
frames=[1,52,153,229,311,382,452,498,546,570,571,638,672]
selected=[int(x) for x in sys.argv[sys.argv.index('--')+1:]] if '--' in sys.argv else []
def rig():
    items=[]
    for f in frames:
        s.frame_set(f)
        bpy.context.view_layer.update()
        cam=s.camera
        active=[ob for ob in s.objects if ob.type=='MESH' and not ob.hide_render]
        verts=sum(len(ob.data.vertices) for ob in active)
        item={'frame':f,'camera':cam.name,'count':len(active),'vertices':verts,'lens':cam.data.lens,'locations':list(cam.location)}
        items.append(item)
        print('TEST',item,flush=True)
        assert cam.name.startswith('A' if f<=570 else 'B')
        assert (f>=571)==any(ob.name.startswith('六翼') for ob in active)
        assert any(ob.name.startswith('正门') for ob in active)==(f<=570)
    assert len(bpy.data.sounds)==1 and bpy.data.sounds[0].packed_file
    assert all(im.packed_file for im in bpy.data.images if im.type=='IMAGE')
    (rdir/'cameras.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf8')
def render():
    s.render.engine='CYCLES'
    if os.getenv('CHECK_ENGINE'):s.render.engine=os.environ['CHECK_ENGINE']
    s.cycles.device='CPU'
    s.cycles.samples=3;s.cycles.max_bounces=1;s.cycles.use_denoising=False
    s.render.resolution_x=288;s.render.resolution_y=512
    s.render.resolution_percentage=100
    for f in selected:
        s.frame_set(f)
        s.render.filepath=str(rdir/(os.getenv('CHECK_ENGINE','')+'%03d.png'%f))
        bpy.ops.render.render(write_still=True)
rig()
if selected:render()
print('TEST OK',flush=True)