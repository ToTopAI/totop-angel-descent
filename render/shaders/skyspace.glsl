vec3 toSky(vec3 v){
 if(aerial>0)return vec3(v.x,v.y*.95882-v.z*.28401,v.z*.95882+v.y*.28401);
 return vec3(v.x,.052336*v.y-.99863*v.z,.99863*v.y+.052336*v.z);
}
vec3 sunVec(){
 if(aerial>0)return normalize(vec3(.045,.202,1.));
 return normalize(vec3(.129,.156,1.));
}
vec3 sunPos(){
 return aerial==1 ? vec3(.042,.491,.869) : vec3(.127,.993,-.103);
}
vec3 skyLight(){return mix(vec3(1.,.928,.843),vec3(1.,.751,.505),aerial==1?1.:smoothstep(8.8,15.7,T));}
float gel(vec2 st,vec2 center,vec2 sz){vec2 u=(st-center)/sz;return exp(-dot(u,u));}
float solar(vec2 proj){
 vec3 sun=sunVec();
 return length(proj-sun.xy/sun.z);
}