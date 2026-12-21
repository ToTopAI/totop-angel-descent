in vec3 P;
in vec3 N;
in vec2 tc;
out vec2 uv;
out vec3 wp;
out vec3 no;
void main(){
 gl_Position=clip(P);
 wp=P; no=N; uv=tc;
}