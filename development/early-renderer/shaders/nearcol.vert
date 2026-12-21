in vec3 P;
in vec2 N;
in vec3 slab;
out vec3 pt;
out vec2 normal;
out vec3 j;
void main(){gl_Position=clip(P);pt=P;normal=N;j=slab;}