#include "skyspace.glsl"
uniform sampler3D tile;
uniform int layer;
uniform sampler2D facade;
uniform int occlude;
in vec2 uv;
out vec4 frag;
// Z in [-1,1] is slab altitude. Coordinates xy are actual lateral positions, not screenspace UVs.
float locTime;
float fg;
float late;
float windowOpen;
float wide;
vec3 wind;
vec3 sunDir;
vec3 rayDir;
float dust;
float dome(vec2 xy){
 if(layer==0){
   if(aerial>0){
      float d=gel(xy,vec2(.005,.117),vec2(.042,.112));
      float rims=gel(xy,vec2(.178,.070),vec2(.083,.036))+gel(xy,vec2(-.192,.027),vec2(.078,.052));
      float shafts=gel(xy,vec2(.018,-.088),vec2(.107,.093));
      float gate=gel(xy,vec2(-.059,.395),vec2(.116,.048))+gel(xy,vec2(.175,.269),vec2(.052,.068));
      return .131-.149*d-.133*rims-.114*shafts-.137*gate+.018*gel(xy,vec2(-.12,-.27),vec2(.42,.15));
   }
   float eye=gel(xy,vec2(.1,.13),vec2(.156,.174));
   return .094+.052*gel(xy,vec2(-.1,-.12),vec2(.22,.46))-.32*eye;
 }
 // Sculpt the lower deck of dense billows, leaving a weather window for the reveal.
 if(aerial>0){
   float flank=gel(xy,vec2(.264,-.012),vec2(.072,.064))+gel(xy,vec2(-.236,-.089),vec2(.086,.028));
   float base=gel(xy,vec2(-.10,-.212),vec2(.333,.045));
   float left=gel(xy,vec2(-.301,.165),vec2(.062,.053));
   float high=gel(xy,vec2(-.047,.435),vec2(.16,.043));
   return -.481+flank*.581+base*.49+.416*left+.52*high;
 }
 float flank1=gel(xy,vec2(-.188,.23),vec2(.149,.072));
 float flank2=gel(xy,vec2(.275,.105),vec2(.089,.052));
 float tongue=gel(xy,vec2(-.295,-.051),vec2(.146,.035));
 float base=gel(xy,vec2(.18,-.337),vec2(.19,.077));
 float belt=gel(xy,vec2(-.039,-.283),vec2(.166,.048));
 float clear=gel(xy,vec2(.035,.046),vec2(.16,.137));
 float body=-.519+.773*flank1+.722*flank2+.7*tongue+.734*base+.28*belt-.167*clear;
 float early=.083+.129*sweep()-.12*gel(xy,vec2(.12,-.44),vec2(.128,.15));
 float gap=gel(xy,vec2(.04,.175),vec2(.31,.128));
 early-=.14*gap;
 return mix(early,body,windowOpen);
}
float sampleField(vec3 position,float shadow){
 vec3 p=position+wind;
 vec3 u=p*vec3(1.54,1.86,2.9);
 u.xy+=vec2(-p.y*.29,p.x*.1);
 if(aerial==1){
    float band=inv(-.24,-.051,p.y);
    u.xy+=.53*vec2(p.y,-p.x);
    u.xy*=1.11;
    u.y+=band*p.y*.75;
    u.y+=.16*sin(p.x*2.01);
 }
 u.y+=.14*p.z;
 u+=vec3(.032,-.021,.016)*textureLod(tile,u*.76+vec3(0.,0.,.0018*locTime),0.).w;
 vec4 f=textureLod(tile,u,0.);
 // The top and underside of the banks narrow into slender ragged tufts.
 float dz=(position.z-1.)/(layer==1?.089:.126);
 float bound=.427*dz*dz;
 float v=dome(position.xy)+.77*(f.r-.5)+.13*(f.a-.5)+.11*(f.g-.5)-bound;
 if(v<-.12)return 0.;
 vec3 v0=vec3(u.xy+vec2(-.014,.009)*locTime*.07,u.z+locTime*.0017);
 vec4 detail=textureLod(tile,v0*3.37+vec3(.187,.41,.32),0.);
 v+=.27*(detail.g-.50)+.15*(detail.w-.50)+.112*(detail.b-.50);
 if(shadow<.76){
    vec4 med=textureLod(tile,v0*11.32+.028*detail.w+.0021*locTime,0.);
    v+=.063*(med.g-.50)+.04*(med.b-.5);
    if(shadow<.05)v+=.028*(textureLod(tile,v0*33.2+.033*med.r,0.).b-.5);
 }
 return aerial==1?smoothstep(-.023,.124,v):smoothstep(-.047,.181,v);
}
float towardsSun(vec3 loc,float n,float g){
 float ds=.0012;float f=0.;
 const int ns=8;
 // cone scattering approximation for a finite solar disk
 vec3 v=sunDir;
 for(int k=0;k<ns;++k){
   if(loc.z>1.121)break;
   loc+=v*ds;
   float w=sampleField(loc+v*ds*(g-.5)*.035,float(k)*.27+.15);
   f+=ds*w;
   ds*=1.805;
 }
 return f;
}
void main(){
 if(occlude==1){
    vec4 a=textureGatherOffset(facade,uv,ivec2(-1,-1),3);
    vec4 b=textureGatherOffset(facade,uv,ivec2( 1,-1),3);
    vec4 c=textureGatherOffset(facade,uv,ivec2(-1, 1),3);
    vec4 d=textureGatherOffset(facade,uv,ivec2( 1, 1),3);
    if(all(greaterThan(min(min(a,b),min(c,d)),vec4(.9999)))) {frag=vec4(0);return;}
 }
 vec3 r=toSky(ray(uv));
 if(r.z<.15){frag=vec4(0);return;}
 rayDir=r/max(.09,r.z);
 wide=float(aerial);fg=float(layer);
 locTime=aerial==1?U:T-15.;
 late=wide>0.?1.:smoothstep(9.,15.,T);
 // wind speed is faster in the lower deck close to the lens
 float v=layer==0?.0031:.0111;
 if(aerial==1) v=layer==0?.0049:.0072;
 wind=vec3(-.018-v*locTime,.026-v*.31*locTime,.003+.00078*locTime);
 wind+=layer==1?vec3(.57,.73,.23):vec3(.089,.45,.57);
 windowOpen=smoothstep(9.45,15.23,T);
 float sunAngle=solar(rayDir.xy);
 float broad=exp(-sunAngle*sunAngle*4.);
 float glow=exp(-sunAngle*sunAngle*21.);
 float glare=exp(-sunAngle*sunAngle*141.);
 sunDir=normalize(sunVec()+(aerial==1?vec3(.059,.028,-.11):vec3(.137,.38,-.23)));
 // optical density integration over a full 3D slab
 float seed=fract(52.982*fract(dot(gl_FragCoord.xy+vec2(31.31*layer,7.71),vec2(.06711056,.00583715)))+jitter.y);
 float size=layer==1?.217:.286;
 int count=(q==0?48:(q==1?90:(q==2?144:208)));
 float stepLen=size/float(count);
 float tau0=(layer==0?126.:185.)*length(rayDir)*stepLen;
 float through=1.;
 vec3 sum=vec3(0.);
 vec3 light=skyLight();
 vec3 ambcol=mix(vec3(.235,.274,.321),vec3(.064,.093,.124),late);
 ambcol*=1.-.5*arrival()*(1.-wide);
 if(aerial==1){
   ambcol=vec3(.071,.11,.154)*(.751+.26*glow);
   if(layer==1)ambcol*=.69;
 }
 float ambPow=.37+.41*broad;
 float inscatter=.71+1.39*glow+1.6*glare;
 if(aerial==0)inscatter*=.61+.44*late-.37*arrival();
 if(aerial==1)inscatter*=.76;
 for(int i=0;i<count;i++){
    float height=.5*size-(float(i)+seed)*stepLen;
    float z=1.-height;
    vec3 loc=rayDir*z;
    float den=sampleField(loc,0.);
    if(den<.001)continue;
    float optical=towardsSun(loc,den,seed)*(aerial==1?226.:(layer==0?112.:189.));
    float phase=exp(-optical*1.26)*.82+exp(-optical*.22)*.16+exp(-optical*.056)*.042;
    if(aerial==1){
        phase=exp(-optical*1.63)*1.32+exp(-optical*.29)*.146+exp(-optical*.053)*.015;
    }
    float powder=1.-exp(-den*2.9);
    float weight=phase*(.68+.57*powder);
    vec3 direct=inscatter*weight*light;
    float skyAI=.48+.34*den+.32*smoothstep(.97,1.11,z);
    vec3 multi=ambcol*(skyAI*ambPow*(.45+.55*exp(-.45*optical)));
    float passed=exp(-den*tau0);
    sum+=(direct+multi)*(through*(1.-passed));
    through*=passed;
    if(through<.003)break;
 }
 frag=vec4(sum,1.-through);
}