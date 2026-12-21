uniform float T;
uniform float U;
uniform float lens;
uniform float scale;
uniform vec2 res;
uniform vec2 jitter;
uniform vec3 cp;
uniform vec3 rt;
uniform vec3 up;
uniform vec3 fw;
uniform int aerial;
uniform int q;
const float pi=3.141592653589793, tau=6.283185307179586;
const vec2 aspect=vec2(.5625,1);
const vec3 white=vec3(1.);
float sat(float f){return clamp(f,0.,1.);}
vec3 sat(vec3 f){return clamp(f,0.,1.);}
float sq(float f){return f*f;}
vec3 ray(vec2 uv){
    vec2 proj=(uv-.5+jitter/res)*aspect/lens;
    return normalize(fw+rt*proj.x+up*proj.y);
}
vec4 clip(vec3 p){
    vec3 r=p-cp;
    float Z=dot(r,fw);
    vec2 xy=(vec2(dot(rt,r),dot(up,r))*lens/aspect-Z*jitter/res)*2.;
    return vec4(xy,Z*1.000001-(aerial==1?2.74:.64),Z);
}
vec2 screen(vec3 p) {
    vec4 c=clip(p);return c.xy/c.w*.5+.5;
}
float hash12(vec2 p){
    vec3 p3=fract(vec3(p.xyx)*.1031);
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float rnd(float p){
    vec3 p3=fract(vec3(p)*vec3(.1031,.1030,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float n2(vec2 p){
 vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),mix(hash12(i+vec2(0,1)),hash12(i+1.),f.x),f.y);
}
float fbm2(vec2 p) {
 float v=0.; float a=.52;
 for(int i=0;i<5;i++){
   v+=a*n2(p); p=mat2(1.66,-1.27,1.27,1.66)*p+vec2(33.67,14.3);a*=.494;
 }
 return v;
}
float lum(vec3 v){return dot(v,vec3(.2126,.7152,.0722));}
float inv(float a,float b,float x){return 1.-smoothstep(a,b,x);}
float opens(){return smoothstep(16.42,19.45,T);}
float wing(){return smoothstep(8.75,16.32,T);}
float sweep(){return smoothstep(7.91,10.32,T);}
float arrival(){return sweep()*(1.-smoothstep(12.,16.,T));}
vec3 unpackSRGB(vec3 c){return pow(max(c,vec3(0)),vec3(2.24));}
vec3 packSRGB(vec3 c){return pow(max(c,vec3(0)),vec3(.454545));}
mat2 rot(float a){float s=sin(a),c=cos(a);return mat2(c,s,-s,c);}
