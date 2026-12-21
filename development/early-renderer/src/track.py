"""THE VIGIL • original incidental score, motion foley and stereo environment."""
from studio import *
import argparse
p=argparse.ArgumentParser()
p.add_argument('name',nargs='?',default='mix_v01')
p.add_argument('--stems',action='store_true')
a=p.parse_args()
start=time.monotonic()
out=Path('mix')
out.mkdir(exist_ok=True)
foley,air,bell,choir,strings,swell,shock=[channel() for _ in range(7)]
small=ir('abbey',132.,8850.)
large=ir('church',70.,5591.)
def mark(s):print(s,round(time.monotonic()-start,2),flush=True)
def whoosh(bus,at,pk,dur,lo,hi,c,l,r,w):
    y,p=pressure(dur,lo,hi,c,l,r,w)
    mix(bus,y,at,pk,p)
def boot(at,pos,detune,pk,pan,short=.89):
    step=load('boots',max(0.,pos-.085),pos+short,rate=detune,lo=58.,hi=8860.)
    step=peak(fade(step,.024,.211))
    mix(foley,step,at-.081/detune,pk,pan)
    mix(foley,impact(.49,117.+pos%12,65.+pos%8,.081,.53,.29),at,pk-8.-.26*(pos%5),pan*.57)
    y=load('shoe',.077,.28,detune,lo=237.,hi=6650.)
    mix(foley,peak(fade(y,.018,.055)),at-.051,pk-10.7-1.2*(pos%5.),pan)
    whoosh(foley,at-.202,pk-26.-3.3*(pos%5.),.40,413.,2769.,.164,.115,.127,pan*1.6)
for j,(cue,pos) in enumerate(zip([.373,.922,1.429,2.036,2.523,3.079,3.612],[.09,1.04,5.75,6.78,7.83,8.87,10.97])):
    boot(cue,pos,[1.088,1.126,1.027,1.099,1.086,1.04,.931][j],[-14.41,-17.02,-15.97,-18.2,-15.27,-18.1,-21.78][j],(-1)**j*.105)
boot(22.072,21.95,.92,-13.91,-.131)
boot(22.347,22.94,1.16,-20.8,.107)
mix(foley,peak(fade(load('shoe',.2,.63,rate=.791,lo=128.),.066,.11)),21.859,-20.1,.212)
whoosh(foley,21.769,-31.6,.62,438,7281,.246,.077,.142,-.43)
# Two packets: the belfry launch and a closer return across the eye.
birds=load('coo',.29,5.81,rate=.957,lo=297.,hi=8290.)
mix(foley,peak(fade(birds,.49,1.97)),5.93,-19.89,np.linspace(-.18,.75,len(birds)))
for onset,scale,power,left,right in [(6.29,1.29,-30.,-.23,.66),(6.37,1.073,-28.77,.05,.79),(6.406,.92,-29.,-.16,.41),(17.45,1.102,-32.5,-.87,-.14),(18.25,.93,-24.37,-.74,.51),(18.61,.802,-28.5,-.43,.69),(19.41,1.12,-27.8,.14,.81)]:
    v=peak(fade(load('flaps',rate=scale,lo=198.,hi=6810.),.079,.277))
    mix(foley,v,onset,power,np.linspace(left,right,len(v)))
for at,freq in [(15.17,.62),(17.08,.47),(18.4,.61)]:
    v=peak(fade(load('flaps',rate=freq,lo=61.,hi=976.),.62,.745))
    mix(foley,v,at,-25.31,np.linspace(.71,-.7,len(v)))
# A city heard from the open porch. Air pressure goes quiet before the movement of the pupil.
for j,(lo,hi,level) in enumerate([(35.,132.,-36.12),(127.,513.,-40.34),(430.,1650.,-49.42),(1750.,7960.,-54.6)]):
    sound=airy(t,lo,hi,.34+.141*j)
    wav=.85+.23*tremolo(t,.77+j*.26)+.14*tremolo(t,1.89+j*.43)
    curve0=curve([(0,.79),(1.53,1.25),(4.,.74),(7.,1.19),(9.,1.64),(10.3,.51),(12.8,1.45),(14.15,.88),(17.43,1.46),(20.64,.71),(21.,.11),(21.58,.08),(22.1,.57),(23.53,.041),(23.89,1.57),(27.9,.77)])
    air+=gain(sound,curve0*wav)*db(level)
# On the cathedral's approach, a distant minor third of the same bell, heard from inside a covered street.
mix(bell,tower(87.307,11.1),6.037,-7.07,-.046)
mix(bell,tower(65.406,9.3),-3.77,-14.65,.406)
mix(bell,tower(65.406,9.81),9.384,-17.74,.092)
bellWet=space(bell,small,.087,86,9100,1.33)
bellHall=space(bell,large,.183,118,6130,.74)
bell=bell+bellWet*db(-4.22)+bellHall*db(-5.13)
foley+=space(foley,small,.031,144,6735,1.27)*db(-9.2)
mark('location')
# Velocity, octave and bandwidth rise separately as the shadow traverses the stone.
whoosh(air,3.383,-28.,3.17,244,2340,1.51,.82,.73,.17)
whoosh(swell,5.77,-15.21,6.31,37,141,2.99,.88,1.124,.05)
whoosh(swell,6.74,-19.95,5.74,92,384,2.014,.973,1.025,-.46)
whoosh(swell,7.28,-24.95,3.88,437,3683,1.57,.54,.812,-.54)
mix(shock,impact(4.9,73.,38.9,1.39,.59,.39),8.613,-13.2)
whoosh(swell,9.491,-20.8,7.48,129,1111,3.736,1.23,1.23,.55)
whoosh(swell,9.603,-16.8,8.727,31,108,3.332,1.43,1.89,.07)
whoosh(swell,10.555,-28.,6.823,1678,10344,3.415,1.78,1.153,.21)
whoosh(swell,14.452,-20.7,5.871,47,277,3.176,1.3,.77,-.36)
whoosh(swell,15.613,-24.1,5.82,1169,5602,1.627,.82,.66,-.67)
whoosh(swell,16.696,-25.31,4.161,252.,1833.,1.72,.77,.72,.48)
mix(shock,impact(3.44,103.,43.66,1.04,.51,.36),16.813,-15.82)
# Recognition. The movement precedes the impact by three film frames.
whoosh(shock,21.287,-19.,.433,129.,953.,.233,.06,.079,-.63)
whoosh(shock,21.31,-23.7,.447,431.,4920.,.16,.053,.089,-.65)
mix(shock,impact(1.97,152.,43.654,.346,.747,.55),21.538,-10.15,-.028)
mix(shock,impact(1.27,98.,42.727,.132,.669,.79),21.681,-17.3,.013)
whoosh(shock,21.48,-20.,1.99,46,147,.15,.07,.46,.047)
mix(shock,impact(.76,81.5,51.4,.137,.647,.18),22.579,-20.67,.025)
# Aerial cut. The sound of the sky opens at frame 570 and falls away over the last beat.
mix(shock,impact(5.03,118.,43.652,1.547,.72,.49),23.738,-9.72,.0)
mix(shock,impact(4.51,106.,65.421,.91,.51,.426),23.794,-15.24,.06)
whoosh(shock,23.39,-14.68,4.72,66,421,.504,.104,.937,-.48)
whoosh(shock,23.39,-18.57,5.73,433,5145,.548,.089,1.09,.61)
whoosh(shock,23.52,-21.63,4.416,1410.,11950.,.493,.13,.83,-.41)
mix(shock,tower(43.653,5.316),23.769,-13.27)
shock+=space(shock,small,.076,118.,6712.,1.83)*db(-7.11)
shock+=space(shock,large,.113,67.,4904.,1.34)*db(-6.72)
mark('pressure')
# Original F-centred suspended harmony. Subharmonics and a beating fifth expand into the frame.
notes=[
 (-.173,87.307,8.94,3.81,2.72,-35.84,0),(.01,130.812,7.69,3.7,2.48,-39.8,-.22),
 (1.31,349.221,6.17,3.83,2.01,-48.2,.27),(3.35,261.63,6.38,2.2,3.44,-40.26,-.41),
 (5.57,43.653,10.11,3.46,3.25,-25.2,0.),(6.69,87.307,7.67,2.33,3.8,-31.28,0.),
 (6.97,92.499,6.87,4.65,1.92,-34.,.15),(8.347,130.81,9.37,4.17,3.81,-32.67,-.21),
 (9.41,174.61,8.29,5.23,1.99,-34.8,.37),(10.47,65.406,10.28,4.2,2.253,-29.41,.06),
 (12.443,43.653,8.441,3.61,2.27,-27.22,-.04),(13.87,196.,6.99,3.22,1.25,-36.8,.43),
 (15.66,87.31,5.24,1.86,1.12,-28.12,-.13),(16.11,103.828,4.94,2.55,1.17,-33.8,.14),
 (21.77,87.307,1.74,.413,.973,-39.,0.),(23.714,43.652,4.814,.257,1.971,-21.7,0.),
 (23.727,87.307,4.79,.333,1.48,-25.23,-.06),(23.732,65.406,4.904,.356,2.11,-25.29,.179),
 (23.85,130.81,4.73,.45,1.87,-28.8,-.17),(23.752,174.61,4.84,.472,1.63,-29.34,.33),
 (24.351,196.,4.86,.678,1.761,-33.93,-.43),(24.893,261.626,4.665,1.112,1.61,-36.55,.174)]
for n,(at,f,d,att,rel,g,pan) in enumerate(notes):
    z=organic(7009+n,f,d,att,rel)
    mix(strings,z,at,g,pan)
strings=bp(strings,28,3575)
strings+=space(strings,large,.053,137,5698,.97)*db(-7.96)
mark('organ')
# The wordless choir comes out of the bell harmonics when the leading feathers catch the sun.
for at,f,d,atk,release,level,pan in [
 (3.008,349.23,4.5,3.13,1.276,-53.35,.38),(7.22,261.63,6.111,3.566,1.824,-42.44,-.27),
 (10.07,174.611,7.18,4.4,2.41,-38.35,-.14),(10.64,349.22,6.174,3.546,2.45,-38.82,.27),
 (12.382,523.248,5.368,2.88,2.19,-44.7,-.57),(13.241,415.30,7.3,2.94,1.38,-41.23,.48),
 (14.44,261.625,6.488,3.21,1.46,-37.78,-.33),(15.76,196.,5.084,2.532,1.26,-40.43,.27),
 (16.83,349.22,4.211,1.895,1.121,-39.43,-.07),
 (23.65,174.614,5.525,.466,2.317,-31.42,.17),(23.65,261.625,5.333,.611,2.683,-34.23,-.33),
 (23.668,349.24,5.812,.571,2.91,-35.14,.34),(23.72,523.25,5.141,.743,2.61,-40.87,-.41),
 (24.74,391.99,4.25,1.063,2.13,-41.22,.071),(25.587,466.165,4.22,.939,2.341,-41.06,-.34)]:
    mix(choir,cantor(f,d,atk,release),at,level,pan)
choir=bp(choir,98.,6457.)
choirWet=space(choir,small,.062,123,8111,1.69)
choirHall=space(choir,large,.136,185.,8890.)
choir=.52*choir+.78*choirWet+.69*choirHall
mark('voices')
# Quiet before the recognition and before the abrupt visual cut. Bass below 120 Hz is mono.
break0=curve([(0,1.),(20.15,.98),(20.62,.78),(20.986,.035),(21.36,.016),(21.93,.184),(22.54,.115),(23.31,.047),(23.58,.179),(23.77,1.),(26.,1.),(27.52,.69),(27.95,.27)])
air=gain(air,curve([(0,1.),(19.,1.),(20.86,.56),(21.34,.29),(22.08,.78),(23.39,.069),(23.73,1.)]))
swell=gain(swell,break0)
foley=gain(foley,curve([(0,1.),(20.51,1.),(20.94,.13),(21.52,.06),(21.78,1.),(22.81,.87),(23.57,.04)]))
strings=gain(strings,break0)
choir=gain(choir,break0)
bell=gain(bell,break0)
mixes={'location':foley,'atmosphere':air,'belfry':bell,'air_pressure':swell,'impacts':shock,'organ':strings,'vox':choir}
for name,value in mixes.items():
    print('%15s   peak=%5.1f RMS=%5.1f'%(name,DB(np.max(abs(value))),DB(rms(value))))
    if a.stems:sf.write(out/(a.name+'_'+name+'.wav'),value,R,subtype='FLOAT')
z=sum(mixes.values())
z=bassMono(bp(z,27.,17000.))
z=fade(z,.091,.359)
# Moderate the final chord in the mobile master while preserving its low octave.
z=gain(z,curve([(0,1.462),(2.8,1.314),(4.6,1.09),(6.,1.),(7.74,.93),(9.72,.97),(12.85,1.019),(16.2,.971),(20.03,.983),(21.44,1.),(22.17,1.099),(23.57,1.),(23.75,.824),(25.19,.891),(26.99,.963),(27.95,.81)]))
z=master(z,-16.19)
path=out/(a.name+'.wav')
sf.write(path,z,R,subtype='PCM_24')
meter=pyln.Meter(R)
print('Integrated %.2f, /second rms'%meter.integrated_loudness(z),DB(np.sqrt(np.mean(z.reshape(28,-1)**2,axis=1))).round(1))
mark(str(path))
