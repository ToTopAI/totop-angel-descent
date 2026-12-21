in vec2 uv;
uniform sampler2D field;
out vec4 frag;
void main(){
 vec4 f=texture(field,uv);
 float amount=aerial==1?.86:mix(.83,.94,smoothstep(11.,16.,T));
 frag=f*amount;
}