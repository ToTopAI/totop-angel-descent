in vec2 uv;
uniform int level;
uniform sampler2D color;
out vec4 frag;
vec3 tap(vec2 p){
 vec3 v=texture(color,p).rgb;
 if(level==0){
    float a=lum(v);
    v*=.025+.975*smoothstep(.141,1.163,a);
    v/=1.+max(.0,a-2.1)*.22;
 }
 return v;
}
void main(){
 vec2 s=1./vec2(textureSize(color,0));
 vec2 x=vec2(s.x,0.),y=vec2(0.,s.y);
 vec3 a=tap(uv-2.*x-2.*y)+tap(uv+2.*x-2.*y)+tap(uv-2.*x+2.*y)+tap(uv+2.*x+2.*y);
 vec3 b=tap(uv-2.*x)+tap(uv+2.*x)+tap(uv-2.*y)+tap(uv+2.*y);
 vec3 c=tap(uv-x-y)+tap(uv+x-y)+tap(uv-x+y)+tap(uv+x+y);
 vec3 s0=.03125*a+.0625*b+.125*c+.125*tap(uv);
 frag=vec4(s0,1.);
}