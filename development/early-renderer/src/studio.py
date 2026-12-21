"""Stereo post, 48 kHz. No speech, model, or recording of an existing soundtrack."""
import numpy as np, soundfile as sf, pyloudnorm as pyln
from pathlib import Path
import json, math,time
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly,lfilter,iirpeak,hilbert
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from scipy.interpolate import PchipInterpolator
from scipy.fft import irfft,rfftfreq
R=48000
N=28*R
rng=np.random.default_rng(821936)
def db(a):return 10**(a/20.)
def DB(a):return 20*np.log10(np.maximum(a,1e-10))
def rms(x):return np.sqrt(np.mean(x*x))
def norm(x,g=0):return x*(db(g)/max(rms(x),1e-8))
def peak(x,g=0):return x*(db(g)/max(np.max(np.abs(x)),1e-6))
def secs(t):return int(round(t*R))
def timeaxis(t):return np.arange(secs(t))/R
t=timeaxis(28.)
def timed(x):return np.arange(len(x))/R
def stereo(x):return np.column_stack([x,x]) if x.ndim==1 else np.copy(x)
def mono(x):return np.mean(x,axis=1) if x.ndim==2 else x
def gain(x,w):return x*(w if x.ndim==1 else w[:,None])
def ease(x):
    w=np.clip(x,0.,1.)
    return w*w*(3.-2.*w)
def fade(x,l=.02,r=.06):
    t=timed(x)
    envelope=ease(t/max(l,1e-5))*ease((len(x)/R-t)/max(r,1e-5))
    return gain(x,envelope)
def curve(p,t=t):
    k,v=np.array(p).T
    return PchipInterpolator(k,v)(np.clip(t,k[0],k[-1]))
def bellcurve(t,c,w):return np.exp(-((t-c)/w)**2)
def bp(x,lo=0,hi=0,order=3):
    if lo>0 and hi>0:f=butter(order,(lo,hi),'bandpass',fs=R,output='sos')
    elif lo>0:f=butter(order,lo,'highpass',fs=R,output='sos')
    elif hi>0:f=butter(order,hi,'lowpass',fs=R,output='sos')
    else:return x
    return sosfilt(f,x,axis=0)
def band(t,lo,hi):
    return norm(bp(rng.standard_normal(len(t)),lo,hi))
def airy(t,lo,hi,width=.74):
    side=band(t,lo,hi)*width
    mid=band(t,lo,hi)
    return norm(np.column_stack((mid+side,mid-side)))
def tremolo(t,freq,taps=7):
    tt=np.arange(-2,len(t)/R*freq+4)/freq
    qq=rng.uniform(-1.,1.,len(tt))
    return PchipInterpolator(tt,qq)(t)
def load(name,start=0,end=1e3,rate=1.,lo=0,hi=0):
    x,f=sf.read('reference/'+name+'.mp3',always_2d=True)
    x=x[round(start*f):round(end*f)]
    f1=round(f*rate)
    if f1!=R:
        from fractions import Fraction
        ratio=Fraction(R,f1).limit_denominator(1500)
        x=resample_poly(x,ratio.numerator,ratio.denominator,axis=0)
    if x.shape[1]==1:x=x[:,0]
    return bp(x,lo,hi)
def mix(target,x,at,level=0,pan=0.,maxpeak=None):
    s=secs(at);n=len(x)
    if (s+n)<=0 or s>=len(target):return
    a=max(0,-s);b=min(n,len(target)-s)
    sig=stereo(x[a:b])*db(level)
    if np.ndim(pan)==0:
        sig*=np.asarray([np.sqrt(1.-pan),np.sqrt(1.+pan)])
    else:
        pos=pan[a:b]
        sig*=np.stack([np.sqrt(1.-pos),np.sqrt(1.+pos)],axis=1)
    if maxpeak is not None and DB(np.max(abs(sig)))>maxpeak:sig=peak(sig,maxpeak)
    target[s+a:s+b]+=sig
def channel():return np.zeros((N,2))
def diffuse(a,imp):return fftconvolve(a,imp,mode='full')[:len(a)]
def ir(room,lo=120.,hi=8200.):
    x=load(room,lo=lo,hi=hi)
    x=fade(x,.001,.08)
    x=x/np.sqrt(np.mean(np.sum(x*x,axis=0)))
    return x
def space(x,room,delay=.022,lo=130.,hi=7600.,width=.76):
    z=mono(bp(x,lo,hi))
    n=len(z)
    out=np.zeros((n,2))
    for l in range(2):
        k=secs(delay+l*.0033)
        out[k:,l]=diffuse(z,room[:,l] if room.ndim>1 else room)[:n-k]
    m=stereo(mono(out))
    side=(out-m)*width
    z=m+side
    return norm(z,DB(rms(x)))
def bassMono(z,f=122.):
    l=mono(z)
    h=bp((z[:,0]-z[:,1])*.5,f,0,3)
    return np.column_stack([l+h,l-h])
def impact(length,f0,f1,decay,weight=.7,noise_amt=.33):
    x=timeaxis(length)
    freq=f1+(f0-f1)*np.exp(-x/.052)
    phase=(2*np.pi/R)*np.cumsum(freq)
    raw=np.sin(phase+.2)+.43*np.sin(2.018*phase-.5)+.23*np.sin(3.014*phase)+.093*np.sin(4.16*phase)
    rough=band(x,31,163)+.45*band(x,110,279)+.16*band(x,390,1190)
    rumble=(raw+noise_amt*rough)*np.exp(-x/decay)
    crack=(band(x,263,1871)*.23+.18*band(x,60,6317))*np.exp(-x/.054)
    return peak(fade(np.tanh(rumble*weight)+crack,.004,.21))
def pressure(length,lo,hi,at,attack,release,swirl):
    x=timeaxis(length)
    y=airy(x,lo,hi,.62)
    distance=np.abs(x-at)
    env=np.exp(-np.where(x<at,distance/attack,distance/release))
    air=env*(.86+.27*tremolo(x,3.8)+.14*tremolo(x,9.16))
    z=fade(gain(y,air),min(.47,length*.137),min(release,.65))
    return peak(z),np.tanh((x-at)*1.31)*swirl
def tower(note=87.307,duration=11.):
    # Recreate isolated modes from the 0.7 to 3.3 second study. Ambient speech does not enter the mix.
    modal=np.array([
      [89.,-6.,3.16],[170.25,-.23,3.34],[212.5,-3.6,2.82],[270.75,-13.1,2.29],
      [357.75,0.,2.08],[431.5,-9.52,1.95],[445.5,-14.,1.63],[532.25,-6.8,1.48],
      [722.75,-12.3,1.39],[734.5,-13.5,1.38],[937.5,-16.9,1.19],[1150.31,-17.2,1.27],
      [1189.,-18.2,.83],[1520.24,-21.3,.763],[1837.54,-21.76,.65],[2275.6,-23.193,.53],
      [3115.5,-25.97,.362],[4161.,-27.9,.31],[5669.,-31.,.26]])
    x=timeaxis(duration)
    stereo_sig=np.zeros((len(x),2))
    for j,(v,g,duration) in enumerate(modal):
        a=v/89.*note
        carrier=x-.00063*np.sin(3.67*x+.3)+.00056*np.sin(x*1.9)
        k=carrier*2*np.pi*a
        env=np.exp(-x/duration)*db(g)*(1.-np.exp(-x/(.012 if j>=5 else .019)))
        phase=rng.uniform(0,6.28)
        dyad=(.39+.00117*a)*2*np.pi
        for l in range(2):
            delta=l*rng.uniform(-.29,.29)
            z=np.sin(k+phase+delta)+.36*np.sin(k+x*dyad+delta*2.)+.093*np.sin(k-x*dyad*.37-phase)
            stereo_sig[:,l]+=z*env
    clank=(.68*band(x,167,1553)+.34*band(x,1572,3204)+.065*band(x,3340,10343))*np.exp(-x/.068)
    stereo_sig+=stereo(clank)
    return peak(fade(stereo_sig,.003,.57))
def organic(seed,f,dur,attack,release,spread=.0021):
    # A section of bowed and airy pipes with slow independent intonation drift.
    rand=np.random.default_rng(seed)
    x=timeaxis(dur)
    body=np.zeros((len(x),2))
    for j in range(4):
        bend=rand.uniform(-spread,spread)+.0016*np.sin(3.726*x+rand.random()*6.28)+.00068*np.sin(14.57*x+rand.random()*6.28)
        phase=(2*np.pi*f/R)*np.cumsum(1.+bend)+rand.uniform(0,6.28)
        z=np.sin(phase)+.42*np.sin(2.*phase+.2)+.222*np.sin(3.*phase+.9)+.115*np.sin(4.002*phase+1.34)
        z+=.073*np.sin(5.*phase)*np.cos(1.84*x+rand.uniform(0,6.28))+.033*np.sin(7.*phase)
        z*=.853+.115*np.sin(2.4*x+j)+.09*np.sin(5.24*x+j*2.72)
        body+=z[:,None]*np.array([.23+.55*(j%2),.89-.644*(j%2)])
    return norm(fade(body,attack,release))
def cantor(f,dur,attack,release):
    # Granulated, staggered vowels, each with its own physical pitch and direction.
    v=load('vowels',.14,1.945,rate=f/498.,lo=91,hi=6337.)
    out=np.zeros((secs(dur),2))
    for i in range(3):
        k=round(rng.uniform(-.81,-.21)*len(v))
        u=rng.uniform(-.76,.76)
        while k<len(out):
            size=min(len(v)-1,int(rng.uniform(.58,.911)*len(v)))
            s=rng.integers(0,len(v)-size)
            amp=rng.uniform(.5,1.)
            dt=np.arange(size)*rng.uniform(.98,1.019)
            idx=np.linspace(0,1,size)
            syllable=mono(v)[np.minimum((dt+s).astype(int),len(v)-1)]
            mix(out,syllable*amp*np.sin(np.pi*idx)**1.5,k/R,0.,u)
            k+=int(secs(.057)+.57*size)
    return norm(fade(out,attack,release))
def limit(x,ceiling=-1.8):
    top=db(ceiling)
    mag=np.max(np.abs(x),axis=1)
    guard=maximum_filter1d(mag,size=secs(.092),origin=secs(.017))
    g=np.minimum(1.,top/np.maximum(.001,guard))
    g=uniform_filter1d(uniform_filter1d(g,size=secs(.014)),size=secs(.007))
    return gain(x,g),g
def master(x,lufs=-16.):
    meter=pyln.Meter(R)
    size=0
    for i in range(4):
        z,g=limit(x*db(size))
        measure=meter.integrated_loudness(z)
        print('master',i,'LUFS=%.2f peak=%.1f reduction=%.1f'%(measure,DB(np.max(abs(z))),DB(g.min())),flush=True)
        if abs(measure-lufs)<.03:break
        size+=lufs-measure
    return z
