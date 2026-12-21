in vec2 uv;
uniform sampler2D fg;
out vec4 frag;
void main(){
 if(uv.x>.64)discard;
 float r=.0054+.004*smoothstep(.33,2.8,T);
 vec4 c=vec4(0);
 for(int i=0;i<64;i++){
  float a=float(i)*2.3999632;
  c+=texture(fg,uv+vec2(cos(a),sin(a))*sqrt((float(i)+.5)/64.)*r/aspect);
 }
 if(c.a<.0001)discard;
 frag=vec4(c.rgb/c.a,c.a/64.);
}