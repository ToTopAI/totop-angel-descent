in vec2 uv;
out vec4 frag;
uniform sampler2D color;
void main(){
 vec3 v=texture(color,uv).rgb;
 float y=lum(v);
 vec3 a=v*1.065;
 // shoulder anchored around 18 percent
 v=mix(a,vec3(1.04)-.5*exp(-(a-.54)*2.),step(.54,a));
 v=mix(vec3(lum(v)),v,1.04);
 vec2 c=uv-.5;
 v*=1.-.48*dot(c,c);
 frag=vec4(packSRGB(max(vec3(.0002),v)),1.);
}