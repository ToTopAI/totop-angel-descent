#include "rig.glsl"
in vec3 P;
in vec2 tc;
in vec3 vane;
out vec3 loc;
out vec2 coord;
out vec3 attrib;
out vec2 chart;
void main(){
 vec3 p=bone(P,vane.z);
 // Reprojection from the measured camera into a fully articulated skeleton.
 loc=p;
 coord=tc;
 attrib=vane;
 chart=vec2(P.x+463.,576.-P.y);
 gl_Position=clip(toLand(p)+vec3(0,.48,0));
}