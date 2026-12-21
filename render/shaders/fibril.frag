#include "wingmath.glsl"
in vec4 fiber;
in vec4 mat;
in vec3 point;
out vec4 col;
void main(){
 vec2 p=point.xy/point.z;
 float id=mat.y,row=mat.w,random=mat.x,loose=mat.z;
 float h=fiber.y,t=fiber.x,u=fiber.z,fa=fiber.w;
 float rim=smoothstep(.704,1.072,u);
 float x=p.x;
 float direct=exp(-sq((x-.089-p.y*.51)/.164));
 float phase=sin(11.*random+4.31*t+.78*id);
 float coarse=n2(vec2(24.*(x+.022*T),3.7*id+2.38*u));
 float exposure=.34+.66*smoothstep(10.,15.63,T);
 float leading=fa<0.?1.:.328;
 if(row== -1.)leading+=.34*opening(x);
 float l=(.35+1.93*direct)*(.26+.89*coarse)*exposure*leading;
 float emissive=(.43+1.82*random*random)*(.44+.36*phase+.18*h+.31*loose);
 vec3 v=mix(vec3(.082,.075,.068),vec3(.46,.417,.37),.19+.42*random+.16*phase+.073*h+.146*coarse);
 vec3 warm=vec3(1.,.664,.382);
 v+=warm*(.078+.12*u+rim*emissive*1.57)*l;
 v*=1.-.23*(1.-smoothstep(-.24,-.04,p.y));
 float coverage=smoothstep(.0,.26,t)*inv(.81,1.,t)*inv(.52,1.,abs(h));
 float opacity=coverage*(.183+.35*rim+.139*loose);
 if(opacity<.006)discard;
 col=vec4(v*exposure,opacity);
}