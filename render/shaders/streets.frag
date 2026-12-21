#include "land.glsl"
in vec3 world;
in vec4 surf;
in float radial;
out vec4 frag;
void main(){
 vec3 n=normalize(cross(dFdx(world),dFdy(world)));
 float tone=surf.x;
 float leaf=1.-smoothstep(.15,.23,abs(surf.z-1.));
 float masonry=smoothstep(.281,.36,surf.y);
 vec3 tiles=mix(vec3(.012,.016,.024),vec3(.085,.053,.047),tone);
 vec3 stone=mix(vec3(.142,.124,.103),vec3(.251,.224,.178),tone);
 vec3 c=mix(tiles,stone,masonry*.78);
 vec3 foliage=mix(vec3(.013,.023,.022),vec3(.054,.067,.028),tone);
 c=mix(c,foliage*surf.y,leaf);
 float lit=max(0.,dot(n,normalize(vec3(.15,.59,.82))));
 float amb=.21+.27*max(0.,n.y);
 float sun=paintLight(world);
 float occ=smoothstep(.003,.022,world.y);
 c*=mix(.33,1.,occ);
 c*=vec3(.78,.854,1.)*amb+valleyTint*lit*(.39*sun+.096);
 float window=pow(sat(.43-.51*cos(world.y*1793.)),12.)*pow(sat(.5+.5*sin(radial*17.)),12.);
 c+=vec3(1.,.57,.25)*window*masonry*(1.-leaf)*step(.67,surf.w)*.46;
 if(surf.z>1.9)c+=valleyTint*(.0085+.043*lit)*(.37+.71*sun);
 c=haze(c+.007,world,sun*.7);
 frag=vec4(c,1.);
}