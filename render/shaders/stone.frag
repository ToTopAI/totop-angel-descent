in vec3 world;
in vec3 normal;
in vec3 touch;
uniform sampler2D wall;
out vec4 frag;
void main(){
 vec3 n=normalize(normal),v=normalize(cp-world);
 vec3 photo=unpackSRGB(textureLod(wall,touch.xy/vec2(928.,3192.),.69).rgb);
 vec3 sun=normalize(vec3(.87,.439,-.191));
 float key=sat(dot(n,sun));
 float shade=smoothstep(7.69,8.87,T-(world.x*.058+world.y*.004+.18*n2(world.xy*.032)));
 float gold=smoothstep(12.04,15.02,T+.06*world.x+.0036*world.y);
 float pitch=smoothstep(364.,436.,touch.x);
 float wear=.51+.54*fbm2(touch.xy*.228);
 float tone=mix(.117,clamp(lum(photo),.043,.185),.511);
 vec3 stone=vec3(1.,.853,.677)*tone*wear*(.65+.37*touch.z);
 vec3 overcast=mix(vec3(.69,.73,.81),vec3(.297,.403,.538),shade);
 float f=.74+.26*key;
 vec3 bounce=stone*overcast*f;
 vec3 rim=vec3(1.,.671,.377)*key*(.049+.312*pitch)*(.27+touch.z)*wear;
 rim*=1.-.87*shade+gold*(.87+.341*n2(vec2(.141*world.x-.017*world.y-.216*T,world.y*.081)));
 bounce+=rim;
 bounce+=vec3(.006,.007,.011);
 frag=vec4(bounce,1.);
}