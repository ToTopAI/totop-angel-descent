import numpy as np,soundfile as sf
from scipy.signal import resample_poly,find_peaks
from scipy.fft import rfft,rfftfreq
files='bell bell2 boots shoe coo flaps abbey church vowels'.split()
group=[]
for name in files:
    x,f=sf.read('reference/'+name+'.mp3',always_2d=True)
    m=x.mean(-1)
    c=int(f*.01)
    r=np.sqrt(np.mean(m[:len(m)//c*c].reshape(-1,c)**2,axis=-1))
    peaks,_=find_peaks(r,distance=27)
    peaks=np.sort(peaks[np.argsort(r[peaks])[::-1]][:10])
    spec=abs(rfft(m))
    bins=rfftfreq(len(m),1/f)
    idx,_=find_peaks(spec,distance=round(len(m)*7/f))
    dominant=idx[np.argsort(spec[idx])[::-1]][:8]
    print(name,'peak %.1f'% (20*np.log10(abs(x).max())),'rms %.1f'%(20*np.log10(np.sqrt(np.mean(m*m)))),'peaks',peaks/100.,'frequencies',bins[dominant].round(1))
    if name in ['abbey','church']: continue
    cue=m[:int((4.4 if name in ('bell','bell2') else 3.6)*f)]
    group.append(resample_poly(cue/(np.max(abs(cue))+.001),240,round(f*.01))*.7)
    group.append(np.zeros(7500))
sf.write('work/audition.wav',np.concatenate(group),24000)
