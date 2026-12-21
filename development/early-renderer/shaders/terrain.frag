#include "land.glsl"
in vec3 world;
in vec2 uv;
in vec3 prop;
uniform sampler2D albedo;
out vec4 frag;
void main(){
 if(prop.x<.04)discard;
 vec3 img=texture(albedo,uv).rgb;
 vec3 c=unpackSRGB(img);
 vec3 sun=vec3(1.,.759,.51);
 float water=prop.y;
 float light=paintLight(world);
 float shine=smoothstep(.31,.91,img.r);
 c*=.78+.25*light;
 c+=vec3(1.,.801,.63)*.82*shine*shine*(.52+.48*light);
 float edge=prop.z;
 c*=.94+.14*edge;
 if(water>.04){
    // Crossing bands of small ripples with a travelling specular response.
    vec2 p=world.xz;
    float wave=n2(vec2(p.x*174.3+U*.51,p.y*423.3-U*.625));
    float wind=n2(vec2(p.x*58.81-U*.24,p.y*814.3-U*.8));
    float swash=.63*wave+.37*wind;
    vec3 surf=vec3(.037,.046,.052)*(.68+.62*swash);
    float beam=exp(-sq((p.x-.03*p.y+.023+.04*U+.018*wave)/(.09+.018*p.y)));
    surf+=sun*(beam*.52+.077*light)*(.34+.84*swash);
    float refl=shine*pow(.72+swash*.53,2.);
    c=mix(c,max(surf,c*(.78+.61*swash))+.25*sun*refl,.64*water);
 }
 c=haze(c,world,light*.69);
 vec3 n=normalize(cross(dFdx(world),dFdy(world)));
 float outSun=sat(dot(n,normalize(vec3(.17,.47,.89))));
 c+=sun*light*.008*outSun;
 frag=vec4(c,prop.x);
}