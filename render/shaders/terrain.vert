in vec3 P;
in vec2 tc;
in vec3 data;
out vec3 world;
out vec2 uv;
out vec3 prop;
void main(){
 world=P;
 uv=tc;
 prop=data;
 gl_Position=clip(P);
}