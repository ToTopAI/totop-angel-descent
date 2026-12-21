#include "skyspace.glsl"
in vec2 uv;
out vec4 frag;
void main(){
 vec3 p=toSky(ray(uv));
 vec2 coord=p.xy/p.z;
 vec2 center=vec2(.273,-.162)+vec2(.014*sin(T*.43),.006*sin(T*.71));
 float radius=.718;
 float diff=abs(length(coord-center)-radius);
 float a=inv(.001,.011,diff)*.098+.024*inv(.011,.038,diff);
 a+=1.94*exp(-sq(diff/.000461));
 frag=vec4(a*vec3(1.,.621,.273)*smoothstep(12.31,15.7,T),1.);
}