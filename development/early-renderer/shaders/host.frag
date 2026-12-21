#include "rig.glsl"
in vec3 loc;
in vec2 coord;
in vec3 attrib;
in vec2 chart;
uniform sampler2D skin;
uniform sampler3D tile;
out vec4 frag;
vec3 ocelli(vec2 uv,vec2 center,vec2 radius,float angle,vec3 base,float delay){
 vec2 a=rot(angle)*(uv-center)/radius;
 if(max(abs(a.x),abs(a.y))>1.33)return base;
 vec2 q=a-vec2(.061*sin(.83*U+delay),-.089+.227*smoothstep(.72,1.12,U-.18*delay));
 float r=length(q);
 float opening=.65+.395*smoothstep(-.35,.97,U+delay*.22);
 float cut=opening-(abs(a.y-.035*a.x)+.44*sq(a.x));
 float rim=smoothstep(.0,.12,cut)*inv(.85,1.12,length(a));
 float pr=.48-.147*smoothstep(.43,1.44,U-.21*delay)+.052*sin(1.92*U);
 float beam=pow(sat(.22+.743*q.y),2.74);
 float ray=n2(normalize(q+.001)*77.3+q*.23);
 vec3 iris=vec3(1.,.41,.047)*(.06+.236*ray+.91*beam)*inv(.75,1.,r);
 iris*=smoothstep(pr-.052,pr+.047,r);
 vec3 gold=vec3(1.,.68,.39);
 iris+=gold*1.27*exp(-sq(length(q-vec2(.27,-.35))/.128));
 iris+=vec3(.073,.063,.057)*inv(.14,.78,length(q+vec2(.14,.32)));
 return mix(base,vec3(.004)+iris,rim*.49);
}
void main(){
 vec4 tex=texture(skin,coord);
 float alpha=tex.a;
 float strand=attrib.z-.99;
 vec3 chroma=unpackSRGB(tex.rgb);
 if(attrib.z>.5){
    float t=attrib.y,v=attrib.x;
    float co=n2(vec2((t-.33*abs(v))*36.,strand*2.32));
    float micro=n2(vec2((t-.29*abs(v))*114.,strand*23.));
    float group=pow(sat(abs(v)),2.);
    float fray=smoothstep(.82,1.033,abs(v)+.099*(micro-.45));
    alpha=(1.-fray)*smoothstep(.0,.32,t)*inv(.88,1.,t)*(.736-.36*strand);
    chroma=mix(chroma,vec3(.52,.381,.293),.34);
    chroma*=.57+.31*co+.26*micro+.15*group;
    chroma*=.55+.47*t+.176*strand;
    chroma+=vec3(.41,.234,.102)*group*(.41+.67*t);
 }else{
    chroma=ocelli(chart,vec2(301.8,551.),vec2(25.4,17.),.13,chroma,.1);
    chroma=ocelli(chart,vec2(623.,556.),vec2(24.,16.3),-.136,chroma,.38);
    chroma=ocelli(chart,vec2(331.,721.),vec2(17.,12.2),-.674,chroma,.76);
    chroma=ocelli(chart,vec2(604.,739.),vec2(17.71,13.6),.689,chroma,.98);
    chroma=ocelli(chart,vec2(344.,422.),vec2(7.9,5.1),.62,chroma,1.23);
    chroma=ocelli(chart,vec2(596.,431.),vec2(7.86,5.1),-.64,chroma,1.5);
 }
 if(alpha<.012)discard;
 vec3 n=normalize(cross(dFdx(loc),dFdy(loc)));
 if(n.z>0.)n=-n;
 vec3 radial=loc-breast();
 float d=length(radial.xy);
 vec3 sun=normalize(vec3(.91,.77,-.28));
 float direct=max(0.,dot(n,sun));
 float back=pow(max(0.,1.+dot(n,normalize(loc))),2.6);
 vec3 gold=vec3(1.,.56,.24);
 vec3 glow=vec3(1.,.722,.431);
 vec3 noise=textureLod(tile,vec3(.0039*radial.xy+vec2(-.017,.026)*U,loc.z*.0007),.73).rgb;
 float veil=.70+.52*noise.r;
 vec3 v=chroma*(.92+.37*direct)*veil;
 v+=glow*chroma*back*.59;
 float edge=smoothstep(.52,.993,chroma.r);
 float breath=sunPulse()*(.54+noise.g*.67);
 v+=glow*1.37*edge*edge*breath;
 float s=length(radial.xy*vec2(.93,.86));
 v+=gold*(.004+.53*exp(-sq(s/22.))+.26*exp(-sq(s/61.)))*breath;
 v+=vec3(.0048,.006,.008);
 if(attrib.z>.5)v=mix(v,vec3(.212,.176,.144),.067);
 frag=vec4(v,alpha);
}