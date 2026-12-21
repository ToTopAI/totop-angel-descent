in vec3 P;
in vec3 N;
in float alloy;
out vec3 world;
out vec3 normal;
out float brass;
void main(){
 world=P;normal=N;brass=alloy;
 gl_Position=clip(P);
}