"""Archive only the necessary shot sources or final review evidence. All paths are local."""
from pathlib import Path
import os,sys,zipfile,json,hashlib,argparse
root=Path(__file__).resolve().parent.parent
os.chdir(root)
p=argparse.ArgumentParser()
p.add_argument('item',choices=['project','review'])
p.add_argument('--directory',type=Path,default=Path('deliver'))
args=p.parse_args()
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def final_inputs():
    schedule=json.loads(Path('renders/negative_2160.build.json').read_text(encoding='utf8'))['segments']
    root=Path('renders/negative_2160')
    revisions={}
    for i,(a,b,n) in enumerate(schedule,1):
        record=json.loads((root/f'part_{i:02d}.build.json').read_text(encoding='utf8'))
        file=Path('docs/shoot_first_six.py' if i<=6 else 'src/shoot.py')
        sha=digest(file)
        assert record.get('capture_revision',sha)==sha
        revisions[i]={'beginFrame':a,'endExclusive':b,'samples':n,'renderer':file.as_posix(),
                      'source_sha256':sha,'pacing':'between frames' if i<=6 else 'between samples'}
    data={'note':'Only GPU cooling intervals differ between the two source revisions. The ten segment build reports contain the command and output hash for each original exposure.',
          'segments':revisions}
    (root/'capture-revisions.json').write_text(json.dumps(data,indent=2),encoding='utf8')
def emit():
    pending={}
    def add(p,asname=None):
        if not p.is_file():raise FileNotFoundError(p)
        pending[asname or p.as_posix()]=p
    def include(pattern):
        for p in sorted(Path().glob(pattern)):
            if p.is_file() and not p.name.startswith('.') and '__pycache__' not in p.parts:add(p)
    for p in ['editorial-plan.json','docs/制作说明.md','docs/声音与素材.md','docs/sound-sources.json','review/audio/source-report.json','review/sources/source-report.json']:
        add(Path(p))
    for k in ['film','master','short']:
        add(Path('finish_'+k+'.json'));add(Path('filtergraphs/'+k+'.ffgraph'))
    if args.item=='project':
        top='天使降临_三维渲染工程'
        add(Path('README.md'));add(Path('requirements.txt'));add(Path('docs/requirements_optional.txt'))
        for pat in ['src/*.py','shaders/*.frag','shaders/*.vert','shaders/*.glsl','data/*.npy','data/*.npz','reference/*.png','reference/*.mp3','mix/mix_v02*.wav','mix/mix_10s.wav']:
            include(pat)
        for row in json.loads(Path('docs/sound-sources.json').read_text(encoding='utf8')):
            assert digest(Path(row['source']))==row['sha256']
        assert len(list(Path().glob('mix/mix_v02_*.wav')))==7
    else:
        top='天使降临_审片与校验'
        final_inputs()
        add(Path('docs/shoot_first_six.py'));add(Path('src/shoot.py'))
        for pat in ['review/film/**/*','review/short/**/*','review/master/**/*','review/layout/*','renders/negative_2160/*.json','renders/negative_2160/exposures.txt','renders/negative_2160.build.json','docs/审片记录.md']:
            include(pat)
        for k in ['film','master','short']:
            d=Path('review')/k
            verification=json.loads((d/'validation.json').read_text(encoding='utf8'))
            timing=json.loads((d/'timing.json').read_text(encoding='utf8'))
            assert verification['passed'] and verification['sha256']==timing['sha256']
            assert digest(Path('deliver')/timing['video'])==timing['sha256']
    args.directory.mkdir(exist_ok=True,parents=True)
    path=args.directory/(top+'.zip')
    pending_file=path.with_suffix('.staging.zip')
    checksum=[]
    with zipfile.ZipFile(pending_file,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4,allowZip64=True) as z:
        for name,source in sorted(pending.items()):
            checksum.append(digest(source)+'  '+name)
            z.write(source,arcname=f'{top}/{name}')
        z.writestr(f'{top}/内部文件校验_SHA256.txt','\n'.join(checksum)+'\n')
        if args.item=='project':
            for d in ['work','deliver','renders','models','bin']:z.mkdir(top+'/'+d+'/')
    with zipfile.ZipFile(pending_file,'r') as z:
        assert z.testzip() is None
        for name,source in pending.items():
            assert hashlib.sha256(z.read(f'{top}/{name}')).hexdigest()==digest(source)
    if path.is_file() and digest(path)!=digest(pending_file):
        older=Path('work')/(path.stem+'_'+digest(path)[:12]+'.zip')
        if path.drive.upper()==older.resolve().drive.upper() or not path.drive:
            path.replace(older)
        else:raise FileExistsError(path)
    pending_file.replace(path)
    print('ARCHIVE',path,len(pending),'assets',path.stat().st_size,'bytes',digest(path),flush=True)
emit()