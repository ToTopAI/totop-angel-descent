in vec3 pt;
in vec2 normal;
in vec3 j;
out vec4 col;
void main(){
 vec2 p=vec2(pt.x*.67-pt.z,pt.y);
 float tex=fbm2(p*18.)+.3*n2(p*80.);
 float exposure=(.013+.035*smoothstep(.62,.999,normal.x))*(j.z==0.?.73:1.);
 float speck=smoothstep(.78,.91,n2(p*110.));
 float block=rnd(j.x+17.*j.z);
 float mortar=max(.22,1.+57.*j.y);
 vec3 base=mix(vec3(.86,.755,.622),vec3(.86,.86,.9),tex*.65);
 float rim=.17*pow(max(0.,normal.y+.32),6.);
 vec3 color=(exposure+rim)*base*(.44+.91*tex)*(.78+.3*block)*mortar*(1.-.74*speck);
 col=vec4(color,1.);
}