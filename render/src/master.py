"""Resumable original 2160 x 3840 negative. Run from the directory containing src/."""
from pathlib import Path
import sys,os,subprocess as sp,hashlib,json,shutil,time,argparse
os.chdir(Path(__file__).resolve().parent.parent)
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def invoke(cmd):
    print('RUN',sp.list2cmdline(cmd),flush=True)
    sp.run(cmd,check=True)
def tool(name):
    p=Path('bin')/(name+'.exe')
    return str(p.absolute()) if p.exists() else (shutil.which(name) or name)
def probe(path):
    s=sp.check_output([tool('ffprobe'),'-v','error','-show_entries','stream=nb_frames,width,height,r_frame_rate,color_space,color_transfer,color_primaries,pix_fmt','-of','json',str(path)])
    return json.loads(s)['streams'][0]
def check(path,n):
    m=probe(path)
    assert (m['width'],m['height'],int(m['nb_frames']),m['r_frame_rate'],m['pix_fmt'])==(2160,3840,n,'24/1','yuv444p10le'),m
    assert all(m[k]=='bt709' for k in ['color_transfer','color_primaries','color_space']),m
    return m
parser=argparse.ArgumentParser()
parser.add_argument('--pace',action='store_true')
parser.add_argument('--only',nargs='+',type=int,help='Render only the series numbered here (starting at 1)')
parser.add_argument('--name',default='negative_2160')
a=parser.parse_args()
# Zero-based, exclusive end frames, number of stratified shutter samples.
schedule=[(0,66,16),(66,138,32),(138,162,18),(162,240,12),(240,324,12),(324,406,14),(406,510,14),(510,522,28),(522,570,16),(570,672,14)]
out=Path('renders')/a.name
out.mkdir(exist_ok=True,parents=True)
start=time.monotonic()
# Compact dependency manifest for safe interruption and resumption.
infiles=list(Path('shaders').glob('*.*'))+list(Path('data').glob('*.npz'))+[Path('data/storm.npy')]+[Path('reference/%02d.png'%i) for i in (4,6,7)]
infiles.extend(Path('src/%s.py'%x) for x in 'camera city dust finish flock fringe glass iron movie plume shoot sky tracery'.split())
deps={p.as_posix():sha(p) for p in sorted(infiles)}
manifest={'inputs':deps,'segments':schedule,'fps':24,'duration':28,'shutter':.54,'version':1}
meta=out/'dependencies.json'
if meta.exists():
    old=json.loads(meta.read_text())
    # The laptop pilot introduced a sample-level rather than frame-level cooling pause.
    # Only this exact pair of source files differs in scheduling. No visual calculation changed.
    first='a5fb7462869948adf7696c26d6c2e1e2a2d7bf46be7ac6a10392e040ab487257'
    later='6485f8e695481db48f0ac149ab5c4107e04cb594766fc6e81de282feb9be0efc'
    if old['inputs'].get('src/shoot.py')==first and deps['src/shoot.py']==later:
        print('Compatible GPU pacing revision. The geometry, shading and exposure settings are unchanged.')
        old['inputs']['src/shoot.py']=later
    if old!=json.loads(json.dumps(manifest)):
        raise RuntimeError("The negative has changed. Choose a new --name or resume with the original source.")
else:meta.write_text(json.dumps(manifest,indent=2),encoding='utf8')
parts=[]
for k,(i,j,n) in enumerate(schedule,1):
    if a.only and k not in a.only:continue
    dest=out/('part_%02d.mp4'%k)
    stats=dest.with_suffix('.build.json')
    cmd=['src/shoot.py','-w','2160','-q','3','-n',str(n),'--ten','--crf','9','--preset','fast','--begin',str(i),'--end',str(j),'-o',dest.as_posix()]
    if a.pace:cmd.append('--pace')
    if dest.is_file() and stats.exists() and json.loads(stats.read_text(encoding='utf8')).get('sha256')==sha(dest):
        print('Verified cached footage',dest,flush=True)
    else:
        invoke([sys.executable,*cmd])
    check(dest,j-i)
    parts.append(dest)
    print('EXPOSED',dest,'time',round(time.monotonic()-start,1),flush=True)
if a.only:sys.exit(0)
txt=out/'exposures.txt'
txt.write_text(''.join('file \''+p.name+'\'\nduration %.12f\n'%((j-i)/24) for p,(i,j,n) in zip(parts,schedule)),encoding='ascii')
temp=out.with_suffix('.building.mp4')
final=out.with_suffix('.mp4')
join=[tool('ffmpeg'),'-v','error','-y','-f','concat','-safe','1','-i',str(txt),'-map','0:v','-c:v','copy','-movflags','+faststart','-metadata','title=天使降临 | Do Not Be Afraid',str(temp)]
invoke(join)
info=check(temp,672)
temp.replace(final)
manifest.update(join=join,probe=info,elapsed=time.monotonic()-start,command=sys.argv,sha256=sha(final))
out.with_suffix('.build.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf8')
print('COMPLETE',final,manifest['sha256'],manifest['elapsed'],flush=True)