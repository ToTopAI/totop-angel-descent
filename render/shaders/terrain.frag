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
    float jet=exp(-sq((p.x-.389+.028*U)/.793));
    beam+=jet*max(0.,wind-.34)*.12;
    surf+=sun*(beam*.52+.077*light)*(.34+.84*swash);
    float refl=shine*pow(.72+swash*.53,2.);
    float ripple=pow(sat(wind),8.)*wave*.47;
    c=mix(c,max(surf,c*(.72+.61*swash))+.29*sun*refl+.34*ripple*sun,.76*water);
 }
 c=haze(c,world,light*.68);
 float mist=smoothstep(7.,31.,world.z)*(.41+.59*n2(world.xz*.33+.064*U));
 c=mix(c,vec3(.193,.213,.243),.239*mist);
 c+=vec3(1.,.727,.492)*(.061*light*mist+.18*smoothstep(31.,76.,world.z)*exp(-sq(world.x/6.15)));
 c=mix(c,vec3(.152,.194,.222),.28*smoothstep(48.,85.,length(world)));
 vec3 n=normalize(cross(dFdx(world),dFdy(world)));
 float outSun=sat(dot(n,normalize(vec3(.17,.47,.89))));
 c+=sun*light*.008*outSun;
 frag=vec4(c,prop.x);
}