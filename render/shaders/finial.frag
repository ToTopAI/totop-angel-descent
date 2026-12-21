in vec3 world;
in vec3 normal;
in float brass;
out vec4 frag;
void main(){
 vec3 n=normalize(normal);
 vec3 view=normalize(cp-world);
 vec3 sun=normalize(vec3(.83,.36,-.34));
 float worn=fbm2(.86*world.xy+world.z);
 float flank=max(0.,dot(n,sun));
 float glint=pow(sat(dot(n,normalize(sun+view))),32.);
 float rim=pow(1.-sat(dot(n,view)),3.);
 float key=1.-.93*sweep()+smoothstep(12.35,15.,T);
 vec3 amb=vec3(.0057,.0061,.0078);
 vec3 bronze=mix(vec3(.012,.011,.009),vec3(.064,.043,.019),worn*brass);
 vec3 spec=vec3(1.,.644,.274);
 vec3 v=amb+bronze*(.33+.55*flank)+spec*key*(.034*flank+.243*glint+.18*rim*flank);
 frag=vec4(v,1.);
}