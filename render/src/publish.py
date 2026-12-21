"""Generate reviewable finishing plans and deliver both timelines from the same negative."""
from pathlib import Path
import os,sys,json,shutil,subprocess as sp,argparse,hashlib
os.chdir(Path(__file__).resolve().parent.parent)
p=argparse.ArgumentParser()
p.add_argument('versions',nargs='*',metavar='version',help='film, master and/or short')
p.add_argument('--plan-only',action='store_true')
p.add_argument('--bench',help='Optional path to video_workbench.py')
args=p.parse_args()
for x in ['work','filtergraphs','deliver','review','renders']:Path(x).mkdir(exist_ok=True)
if Path('bin/ffmpeg.exe').is_file():os.environ['PATH']=str(Path('bin').absolute())+os.pathsep+os.environ['PATH']
def write(path,msg):
    Path(path).write_text(msg,encoding='utf8')
def save(name,obj):
    write(name,json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def digest(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def build(key):
    if key not in ('film','master','short'):p.error('Unknown version '+key)
    short=key=='short'
    big=key=='master'
    w=2160 if big else 1080
    h=w*16//9
    source='renders/negative_2160.mp4'
    sound='mix/mix_10s.wav' if short else 'mix/mix_v02.wav'
    t0,t1=(420,660) if short else (0,672)
    d=(t1-t0)/24.
    vname='filtergraphs/'+key+'.ffgraph'
    output={'film':'deliver/天使降临_28秒_1080p.mp4','master':'deliver/天使降临_28秒_4K.mp4','short':'deliver/天使降临_10秒_1080p.mp4'}[key]
    tag='天使降临 | Do Not Be Afraid'+(' • 10s' if short else '')
    # Render input is display-referred 4:4:4 BT.709 at 10 bits. Dither only at delivery.
    graph=(
        f'[0:v:0]trim=start_frame={t0}:end_frame={t1},setpts=PTS-STARTPTS,\n'
        f'zscale=w={w}:h={h}:filter=lanczos:param_a=3:dither=error_diffusion:rangein=limited:range=limited:chromal=left,\n'
        'format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[vout];\n'
        f'[1:a:0]atrim=start_sample=0:end_sample={(t1-t0)*2000},asetpts=PTS-STARTPTS[aout]\n')
    write(vname,graph)
    targ={'codec':'libx264','args':['-crf','14.2' if big else '13.8','-preset','slow','-tune','film','-threads','14',
          '-profile:v','high','-level:v','5.1' if big else '4.1','-g','48',
          '-maxrate','108M' if big else '35M','-bufsize','132M' if big else '43M','-chroma_sample_location','left',
          '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
          '-metadata','title='+tag,'-metadata:s:v:0','handler_name=Picture','-metadata:s:a:0','handler_name=Stereo','-video_track_timescale','24000'],
          'pixel_format':'yuv420p','fps':'24','width':w,'height':h}
    plan={'version':1,'inputs':[source,sound],'filtergraph':vname,'output':output,
          'work_dir':'review/'+key+'/export','video_map':'[vout]','audio_map':'[aout]','video':targ,
          'audio':{'codec':'aac','args':['-b:a','320k','-ac','2'],'sample_rate':48000},
          'validation':{'duration':d,'duration_tolerance':.021,'codec':'h264','profile':'High','pixel_formats':['yuv420p'],'lufs':-16.,'true_peak':-1.5,'loudness_range':11}}
    return plan
def portable(plan):
    out=Path(plan['output'])
    work=Path(plan['work_dir'])
    work.mkdir(exist_ok=True,parents=True)
    dest=out.with_suffix('.pending.mp4')
    cmd=['ffmpeg','-nostdin','-y','-v','error','-stats']
    for x in plan['inputs']:cmd+=['-i',x]
    v,a=plan['video'],plan['audio']
    cmd+=['-filter_complex',Path(plan['filtergraph']).read_text(),'-map',plan['video_map'],'-map',plan['audio_map'],'-c:v',v['codec'],*v['args'],'-pix_fmt',v['pixel_format'],'-r',v['fps'],'-c:a',a['codec'],*a['args'],'-ar',str(a['sample_rate']),'-movflags','+faststart',str(dest)]
    save(work/'command.json',cmd)
    sp.run(cmd,check=True)
    payload=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(dest)]))
    vid,aud=payload['streams']
    assert int(vid['nb_frames'])==round(plan['validation']['duration']*24)
    assert vid['width']==v['width'] and vid['height']==v['height'] and vid['pix_fmt']==v['pixel_format'] and vid['avg_frame_rate']=='24/1'
    assert int(aud['sample_rate'])==a['sample_rate'] and int(aud['channels'])==2
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(dest),'-f','null','-'],check=True)
    save(work/'probe.json',payload)
    write(work/'sha256.txt',digest(dest)+'  '+str(out)+'\n')
    if out.exists():out.replace(work/('previous-'+digest(out)[:12]+'.mp4'))
    dest.replace(out)
    print(out,'verified')
for key in args.versions or ('film','master','short'):
    data=build(key)
    name='finish_'+key+'.json'
    save(name,data)
    if not args.plan_only:
        if args.bench:
            sp.run([sys.executable,args.bench,'render-ffmpeg',name],check=True)
        else:
            portable(data)