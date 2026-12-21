#include "rig.glsl"
in vec2 uv;
out vec4 frag;
void main(){
 vec3 p=landLocal(ray(uv));
 vec2 pos=p.xy*(D/p.z)-breast().xy;
 pos.y*=1.044;
 float rad=length(pos);
 float a=atan(pos.y,pos.x);
 float dev=abs(rad-174.4-1.73*sin(.845*U));
 vec3 gold=vec3(1.,.56,.237);
 float travel=.52+.43*pow(.5+.5*sin(3.*a+.69*U),6.)+.52*exp(-sq((U-.77)/.45));
 vec3 v=gold*travel*(3.13*exp(-sq(dev/.73))+.158*exp(-sq(dev/4.3))+.057*exp(-sq(dev/13.)));
 v+=gold*sunPulse()*(.158*exp(-sq(rad/128.))+.068*exp(-sq(rad/256.))+4.61*exp(-sq(rad/31.)));
 frag=vec4(v,1.);
}