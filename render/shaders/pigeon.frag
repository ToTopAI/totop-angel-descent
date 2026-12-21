in vec3 pos;
in vec3 color;
out vec4 frag;
void main(){
 vec3 n=normalize(cross(dFdx(pos),dFdy(pos)));
 float rim=pow(sat(dot(n,normalize(vec3(.71,.52,-.1)))),3.);
 vec3 haze=vec3(.003,.0032,.004)*length(pos)*.009;
 frag=vec4(color*.68+vec3(.134,.103,.065)*rim*.47+haze,1.);
}