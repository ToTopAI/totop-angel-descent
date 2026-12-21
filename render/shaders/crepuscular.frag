#include "rig.glsl"
in vec2 uv;
uniform sampler3D tile;
out vec4 frag;
void main(){
 vec3 loc=landLocal(ray(uv));
 vec2 p=loc.xy/loc.z;
 float h=.146-p.y;
 float a=(p.x-.006)/max(.019,h+.027);
 float theta=atan(p.x-.003,h+.003);
 float strip=fbm2(vec2(8.85*theta+.04*U,1.04+.057*U));
 float dust=fbm2(vec2(46.5*theta-.026*U,.79+.023*U));
 float veil=n2(vec2(.279,theta*88.6-.036*U));
 float smear=.46*n2(vec2(.73,theta*31.1-.066*U))+.27*strip+.15*dust+.107*veil;
 float r0=exp(-sq((a+.296)/.068))+.591*exp(-sq((a-.132)/.054))+.76*exp(-sq((a-.026)/.119));
 float spark=exp(-sq((a+.249)/.019))+.87*exp(-sq((a-.111)/.037))+.61*exp(-sq((a-.019)/.012));
 float d=.14*inv(.16,.71,abs(a))+.86*pow(smear,3.)+.463*smear*r0+.17*spark;
 float cover=smoothstep(.107,.326,h)*inv(.39,.531,h)*inv(.28,.92,abs(a));
 float through=smoothstep(.16,.37,h);
 float shadow=mix(-.71,-.97,smoothstep(0.,3.8,U));
 float shade=exp(-sq((a-shadow)/.158))+exp(-sq((a+shadow)/.183));
 float halo=1.+.24*exp(-sq((U-.97)/.862))-.361*shade+.23*exp(-sq((U-3.27)/1.01));
 d*=halo;
 vec3 v=vec3(1.,.64,.336)*(.164+.41*d)*d*cover;
 v*=.86+.35*textureLod(tile,vec3(p*1.38+.012*U,.86),1.).x;
 float ambient=smoothstep(.25,.411,h)*inv(.414,.53,h);
 vec3 haze=mix(vec3(.159,.186,.196),vec3(.427,.307,.241),inv(.18,.54,abs(a)));
 v+=haze*(.042+.096*smear)*ambient;
 v+=vec3(1.,.719,.467)*.118*exp(-sq((p.y+.312)/.047)-sq((p.x-.006)/.205));
 frag=vec4(v,.083*ambient);
}