#include "skyspace.glsl"
in vec2 uv;
uniform sampler2D color;
uniform sampler2D b0;
uniform sampler2D b1;
uniform sampler2D b2;
uniform sampler2D b3;
uniform sampler2D b4;
uniform sampler2D b5;
uniform sampler2D b6;
out vec4 frag;
vec3 fine(sampler2D tx,vec2 pos){
  vec2 d=.53/vec2(textureSize(tx,0));
  return .25*(texture(tx,pos+d).rgb+texture(tx,pos-d).rgb+texture(tx,pos+vec2(-d.x,d.y)).rgb+texture(tx,pos+vec2(d.x,-d.y)).rgb);
}
vec3 response(vec3 x){
 // Linear photographic midtones with a soft paper white and a gentle toe.
 vec3 c=max(vec3(0.),x);
 c*=1.-.21*exp(-c*21.);
 c*=1.08;
 vec3 v=mix(c,1.006-.52*exp(-(c-.486)*1.93),step(.486,c));
 return v;
}
vec3 rays(vec2 u,vec2 center){
 vec2 p=u;
 vec2 delta=(center-u)*.01345;
 vec3 amount=vec3(0.);
 float w=.058;
 for(int i=0;i<24;i++){
    p+=delta;
    vec3 v=texture(b1,p).rgb;
    amount+=v*w;
    w*=.973;
 }
 return amount;
}
void main(){
 vec2 c=uv-.5, d=1./res;
 float rr=dot(c*vec2(.916,1.),c*vec2(.916,1.));
 float r=length(c);
 vec2 p=uv;
 // Radial aberration and a subtle gate crop to conceal the physical sensor boundary.
 vec2 ca=c*rr*1.63/1080.;
 vec3 base=vec3(texture(color,p+ca).r,texture(color,p).g,texture(color,p-ca).b);
 vec3 box=fine(color,p);
 vec3 detail=base-box;
 base+=detail*(.29+.13*float(aerial));
 vec3 high=fine(b0,p);
 vec3 spread=.186*high+.172*fine(b1,p)+.164*fine(b2,p)+.153*fine(b3,p)+.148*fine(b4,p)+.116*fine(b5,p)+.061*fine(b6,p);
 float reveal=smoothstep(11.,16.43,T);
 float wide=float(aerial);
 float bloom=.247+.050*wide+.154*reveal;
 bloom+=.211*exp(-sq((T-15.46)/1.07));
 vec3 heat=vec3(1.,.94,.842);
 vec3 halation=heat*spread*bloom;
 halation+=vec3(.132,.027,.014)*.37*max(vec3(.0),texture(b2,p).rgb-high);
 float lux=1.+.034*(1.-wide)*sin(T*.74)+.078*exp(-sq((T-2.9)/1.33));
 lux*=1.-.082*smoothstep(14.6,16.74,T)+.051*smoothstep(18.,21.,T);
 lux*=1.+.14*exp(-sq((T-23.84)/.383));
 if(wide>.5){
    vec2 center=vec2(.50,.661);
    halation+=rays(p,center)*vec3(1.,.891,.745)*.061*smoothstep(.0,.137,distance(p,center));
    lux*=.884;
 }else if(T>9.05){
    vec2 center=screen(vec3(.127,.993,-.103)*500.);
    float s=exp(-sq((T-15.5)/2.71));
    halation+=rays(p,center)*heat*(s*.158+.029*reveal);
    // Very faint internal reflection, changing with aperture angle.
    float flare=exp(-sq(length((p-.5+(center-.5)*.713)*aspect)/.035));
    halation+=s*vec3(.0064,.005,.003)*flare;
 }
 vec3 v=max(vec3(.000014),base*lux+halation);
 float y=lum(v);
 // Film stock with a cool shadow balance, natural limestone greys and amber whites.
 float shade=1.-smoothstep(.074,.531,y);
 float mid=.5+.5*smoothstep(.011,.19,y);
 float skyMask=smoothstep(4.19,6.12,T);
 float chroma=1.022-.121*smoothstep(.57,2.,y);
 v=mix(vec3(y),v,chroma);
 float azure=inv(.08,.28,v.r-v.b)*skyMask;
 v*=mix(vec3(.928,1.008,1.126),vec3(1.04,1.01,.993),mid);
 v*=mix(vec3(1.),vec3(.776,1.018,1.251),azure*shade*(.44+.41*wide));
 v+=vec3(.0009,.00104,.00136)*shade;
 float roll=dot(c*vec2(.75,1.),c*vec2(.75,1.));
 float vignette=1.-.67*roll-.37*roll*roll;
 v*=vignette;
 v=response(v);
 vec3 signal=packSRGB(v);
 // 35 mm grain at the display size. Independent exposure every film frame.
 vec2 grainCoord=gl_FragCoord.xy;
 float frame=floor(T*24.);
 float grain=hash12(grainCoord+frame*vec2(.68,.91))+hash12(1.327*grainCoord.yx+frame*vec2(.17,.34))-1.;
 signal+=grain*(.014-.007*smoothstep(.39,.86,lum(signal)))*min(1.09,sqrt(scale));
 frag=vec4(sat(signal),1.);
}