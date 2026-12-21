#include "wingmath.glsl"
#include "feathergeom.glsl"
in vec3 param;
out vec4 ax;
out vec3 loc;
out vec3 eyeDir;
out vec3 secondary;
void main(){
 float x=param.x,f=param.y,row=param.z;
 float id=row+4.;
 vec3 s=shaftPosition(x,row,f,id);
 vec3 p=vec3(x,s.x,1.)*s.y;
 vec3 wp=toWorld(p)*1350.;
 gl_Position=clip(wp);
 loc=p;
 ax=vec4(x+travel()*(.837+.077*id),f,row,s.z);
 eyeDir=normalize(p);
 secondary=vec3(0.);
}