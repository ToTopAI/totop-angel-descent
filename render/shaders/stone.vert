in vec3 P;
in vec3 N;
in vec3 attr;
out vec3 world;
out vec3 normal;
out vec3 touch;
void main(){
    world=P;normal=N;touch=attr;
    gl_Position=clip(P);
}