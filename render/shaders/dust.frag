in vec2 uv;
in float light;
in float nearD;
out vec4 frag;
void main(){
 float a=length(uv);
 if(a>.99)discard;
 float k=mix(exp(-sq(a*1.82)),inv(.65,1.,a)*.71,nearD);
 frag=vec4(vec3(1.18,.837,.474),k*light);
}