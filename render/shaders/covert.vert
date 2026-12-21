#include "wingmath.glsl"
#include "feathergeom.glsl"
in vec3 coord;
in vec4 position;
in vec4 profile;
out vec3 loc;
out vec4 ax;
out vec3 eyeDir;
out vec3 secondary;
void main(){
 float s=coord.x,f=coord.y,row=coord.z;
 float id=profile.w;
 float side=sign(row);
 float delay=.83+.11*sin(18.14*id);
 float x=position.x+s*position.y-delay*(travel()-.116);
 float arc=sin(pi*s);
 float t=opening(x);
 float freeEnd=pow(max(.001,1.-s),2.9);
 float beamWidth=pow(smoothstep(.0,.432,s),.543);
 float flutter=.0081*cos(x*17.+.827*T+id)+.0033*cos(.795*T+x*22.+id*6.34);
 float w=position.z*(.02+.97*beamWidth)*(.95+.139*sin(5.81*s+.55*id+T*.53));
 w*=1.+.061*cos(23.5*s+id*3.41+.57*T)+.013*sin(47.*s+id);
 w*=1.-(side<0.?.336:.12)*t;
 float offset=mix(position.w,profile.x,s)+profile.y*arc+flutter*(.18+.82*freeEnd);
 float crease=.08*w*f*abs(f)*sin(T*.54+id*1.74+x*11.);
 float h=cutline(x,side)+side*(offset*(1.-t*(side<0.?.317:.08))+abs(w)*.92)+f*w+crease;
 float z=profile.z+.088*x*x+.008*f*f-.0023*exp(-sq(f/.07))-.026*arc+.006*cos(.622*T+id*8.6);
 float lean=.018*freeEnd*sin(.812*T+id*1.13);
 z+=lean+.006*f*sin(x*12.+id*5.45);
 h+=freeEnd*lean*.62;
 vec3 p=vec3(x,h,1.)*z;
 gl_Position=clip(toWorld(p)*1350.);
 loc=p;
 ax=vec4(x+delay*travel()+id*.069,f,row,w);
 eyeDir=normalize(p);
 secondary=vec3(s,id,freeEnd);
}