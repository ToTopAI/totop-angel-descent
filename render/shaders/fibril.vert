#include "wingmath.glsl"
#include "feathergeom.glsl"
in vec4 guide;
in vec4 data;
in vec2 coeff;
out vec4 fiber;
out vec4 mat;
out vec3 point;
void main(){
 float t=guide.x,h=guide.y,row=guide.z,id=row+4.;
 float x0=guide.w-travel()*(.837+.077*id);
 float rand=data.w,fa=sign(data.x);
 float f=mix(data.x,data.y,t);
 float u=abs(f);
 float r=sin(rand*14.28);
 float twist=cos(rand*25.73);
 float w=shaftPosition(x0,row,0.,id).z;
 float flex=.133*sin(x0*11.+id)+.183*sin(id*5.04+fa);
 float arise=(.78+.19*r+flex-.082*fa)+.24*t;
 float x=x0-w*abs(f-data.x)*arise;
 float b=sin(t*pi);
 float flutter=.47*sin(9.*x0+T*.84+id)+.38*sin(31.*x0+T*1.22+rand);
 float loose=coeff.x;
 x+=w*.279*loose*(twist*.32*sin(2.47*t)+.68*flutter*t*t);
 f+=fa*(.066*r*b+.042*twist*sin(3.73*t)+.046*flutter*loose*t);
 float focus=1.-pow(t,3.);
 x+=h*data.z*focus;
 vec3 s=shaftPosition(x,row,f,id);
 s.y-=.00078+(coeff.y+.21)*(.0071*b+.0053*t)+.0012*loose;
 vec3 p=vec3(x,s.x,1.)*s.y;
 gl_Position=clip(toWorld(p)*1350.);
 point=p;
 fiber=vec4(t,h,u,fa);
 mat=vec4(rand,id,loose,row);
}