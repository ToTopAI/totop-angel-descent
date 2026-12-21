in vec3 P;
in vec4 stats;
in float rangle;
out vec3 world;
out vec4 surf;
out float radial;
void main(){
 gl_Position=clip(P);world=P;surf=stats;radial=rangle;
}