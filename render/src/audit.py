"""Full decoded-frame, timestamps, channel alignment, size and peak-level review of promoted files."""
from pathlib import Path
import sys,os,json,hashlib,subprocess as sp,argparse
import numpy as np,soundfile as sf
from scipy.signal import correlate
os.chdir(Path(__file__).resolve().parent.parent)
if Path('bin/ffmpeg.exe').exists():os.environ['PATH']=str(Path('bin').absolute())+os.pathsep+os.environ['PATH']
p=argparse.ArgumentParser()
p.add_argument('versions',nargs='*')
p.add_argument('--bench',help='Optional path to the editing workbench')
p.add_argument('--skip-strips',action='store_true')
a=p.parse_args()
def text(path):return Path(path).read_text(encoding='utf8')
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def launch(cmd):
    print(sp.list2cmdline(cmd),flush=True)
    sp.run(cmd,check=True)
def command(cmd):
    return sp.check_output(cmd)
def qa(key):
    plan=json.loads(text('finish_'+key+'.json'))
    path=Path(plan['output'])
    tag=plan['video'];v=plan['validation'];n=round(24*v['duration'])
    out=Path('review')/key;out.mkdir(exist_ok=True,parents=True)
    if a.bench:
        launch([sys.executable,a.bench,'validate',str(path),'--width',str(tag['width']),'--height',str(tag['height']),
        '--duration',str(v['duration']),'--duration-tolerance','0.021','--fps','24','--audio-rate','48000',
        '--lufs',str(v['lufs']),'--true-peak',str(v['true_peak']),'--pixel-format','yuv420p','--profile','High','--codec','h264',
        '--subtitle-streams','0','--report',str(out/'validation.json')])
    caps=[sys.executable,'src/review.py',str(path),str(out)]
    if a.bench:caps+=['--bench',a.bench]
    if key=='master' or a.skip_strips or not a.bench:caps+=['--flow-only']
    if key in ('short','proof'):caps+=['--teaser']
    launch(caps)
    if a.bench and not a.skip_strips and key in ('film','short','master'):
        times={'film':'0.125,1.875,4.167,6.958,8.917,12.54,14.792,16.625,18.375,20.17,21.458,22.917,23.708,23.75,25.167,26.792,27.917',
            'short':'0,0.667,1.833,3.333,4.125,4.917,6.207,6.25,8.167,9.917',
            'master':'1.833,7.625,14.875,20.208,22.833,26.583'}[key]
        launch([sys.executable,a.bench,'stills',str(path),str(out/'stills'),'--times',times])
    img=json.loads(text(out/'frame-check.json'))
    assert len(img)==n,(len(img),n)
    clip=command(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_packets','-show_entries',
          'stream=width,height,codec_name,color_space,color_range,color_transfer,color_primaries,avg_frame_rate,r_frame_rate,sample_aspect_ratio,pix_fmt,profile,start_time,duration:packet=pts_time,duration_time','-of','json',str(path)])
    info=json.loads(clip)
    t=np.array(sorted(float(p['pts_time']) for p in info['packets']))
    assert len(t)==n
    pts_error=float(abs(t-np.arange(n)/24.).max())
    stream=info['streams'][0]
    assert stream['avg_frame_rate']=='24/1' and stream['r_frame_rate']=='24/1'
    assert stream['width']==tag['width'] and stream['height']==tag['height']
    assert stream['sample_aspect_ratio']=='1:1'
    assert all(stream[k]=='bt709' for k in ['color_space','color_primaries','color_transfer']),stream
    assert stream['color_range']=='tv'
    assert pts_error<.00001
    aa=command(['ffmpeg','-v','error','-xerror','-i',str(path),'-map','0:a:0','-ar','48000','-ac','2','-c:a','pcm_f32le','-f','f32le','pipe:1'])
    comp=np.frombuffer(aa,'float32').reshape(-1,2)
    ref,sr=sf.read(plan['inputs'][1])
    assert sr==48000 and len(ref)==n*2000
    overlap=min(len(ref),len(comp))
    assert abs(len(ref)-len(comp))<1025
    ref=ref[:overlap];comp=comp[:overlap]
    corr=[float(np.corrcoef(ref[:,i],comp[:,i])[0,1]) for i in range(2)]
    coarse=correlate(comp.mean(1),ref.mean(1),mode='full',method='fft')
    lag=int(np.argmax(coarse)-overlap+1)
    assert min(corr)>.985 and abs(lag)<3,(corr,lag)
    cuts=[f['frame'] for f in img if f['delta']>30.]
    repeats=[f['frame'] for f in img[1:] if f['delta']<.05]
    assert cuts==[n-(90 if n==240 else 102)],cuts
    assert not repeats,repeats
    digest1=digest(path)
    prior=out/'export'/'validation.json'
    if prior.exists():
        before=json.loads(text(prior))
        assert before['sha256']==digest1 and before['passed']
    assert min(f['luma'] for f in img)>20. and max(f['dark'] for f in img)<.82
    with path.open('rb') as f:b=f.read(2**20)
    assert 0<=b.find(b'moov') and (b.find(b'mdat')<0 or b.find(b'moov')<b.find(b'mdat'))
    row=dict(video=path.name,sha256=digest1,bytes=path.stat().st_size,frames=len(img),pts_max_error_s=pts_error,mp4_faststart=True,stream=stream,
             hard_cuts=cuts,no_change=repeats,min_mean_luma=min(x['luma'] for x in img),max_white_fraction=max(x['clip'] for x in img),
             sound_lag_samples=lag,correlation_per_channel=corr,audio_samples=n*2000,nominal_length_s=n/24.,decoded_audio_samples=len(aa)//8,
             edit_joins=[{'index':j,'delta':img[j]['delta'],'prev_delta':img[j-1]['delta'],'next_delta':img[j+1]['delta']} for j in ([66,138,162,240,324,406,510,522,570] if n==672 else [90,102,150])])
    (out/'timing.json').write_text(json.dumps(row,ensure_ascii=False,indent=2),encoding='utf8')
    (out/'sha256.txt').write_text(digest1+'  '+path.name+'\n',encoding='utf8')
    print('AUDIT PASS',key,digest1,lag,corr,pts_error,flush=True)
for key in a.versions or ['film','master','short']:qa(key)