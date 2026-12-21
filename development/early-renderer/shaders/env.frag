#include "skyspace.glsl"
in vec2 uv;
uniform sampler2D field;
out vec4 frag;
void main(){
 vec3 r=ray(uv);
 vec3 u=toSky(r);
 vec2 proj=u.xy/max(u.z,.11);
 vec4 clouds=texture(field,uv);
 float late=aerial==1?1.:smoothstep(8.9,15.,T);
 float d=solar(proj);
 vec3 sun=skyLight();
 float aes=1.-.62*(1.-float(aerial))*arrival();
 vec3 atm=mix(vec3(.218,.286,.35),vec3(.106,.165,.225),late);
 if(aerial>0)atm*=.57;
 vec3 distant=mix(vec3(.54,.552,.58),vec3(.197,.224,.269),late);
 vec3 color=mix(distant,atm,smoothstep(-.26,.58,u.y+.48));
 color+=sun*(.093/(d+.043)+.8*exp(-sq(d/.044))+2.*exp(-sq(d/.017))+.004/(d*d+.00013));
 vec3 base=clouds.rgb+color*(1.-clouds.a)*aes;
 if(aerial>0){
   float curtain=inv(-.326,-.18,proj.y);
   float d0=sq((proj.x-.02)/.084);
   vec3 skyEdge=mix(vec3(.201,.237,.274),vec3(.641,.452,.309),exp(-d0)*.87);
   base=mix(base,skyEdge,curtain);
   base+=vec3(.61,.416,.252)*exp(-sq((proj.x-.014)/.053)-sq((proj.y+.293)/.051));
 }
 else base=mix(base,vec3(.215,.238,.25),.12*inv(-.11,.0,proj.y));
 frag=vec4(base,1.);
}