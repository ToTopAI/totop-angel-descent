// Coordinate frame centred on zenith. A value of 1 in this frame is about 90 km (rendered in a local depth range).
vec3 eyeCore(){
 float f=smoothstep(8.,15.68,T);
 return vec3(-.020+.007*sin(.54*T-2.), .074+.015*sin(.68*T-1.81)+.57*(1.-f),1.314);
}
float wtime(){return T-13.;}
float rise(float x){
 // slow successive rows moving past the observer ahead of the eye
 float a=T+.46*x;
 return .45*(1.-smoothstep(8.6,15.95,a))+.035*sin(.454*T+.77+x*1.76)+.005*cos(1.13*T+x*8.3);
}
float opening(float x){
 float l=smoothstep(16.33,19.61,T-.36*x);
 return l*(.94+.061*smoothstep(21.49,21.79,T))+.013*sin(.94*T)*l;
}
float baseSlope(float x,float opening){
 return mix(.86+.087*sin(.47*T),.343+.035*sin(.75*T),opening)+x*.16;
}
float cutline(float x,float flank){
 float o=opening(x);
 float radius=max(0.,1.-sq((x+.007)/.342));
 float shut=.038+rise(x)+.064*x*x;
 float seam=mix(shut,eyeCore().y/1.314-.001+.008*cos(13.*x+T*.58),o);
 return seam+baseSlope(x,o)*x+flank*mix(-.013,.171*pow(radius,.72),o);
}
vec3 toWorld(vec3 p){return vec3(p.x,.052336*p.y+.99863*p.z,-.99863*p.y+.052336*p.z);}
float gazeTime(){
 return smoothstep(21.37,21.64,T);
}
vec2 watch(){
 float t=T;
 float a=gazeTime();
 float s=smoothstep(17.88,20.73,t);
 float right=mix(-.296,.458,s);
 right+=.021*sin(3.14*s)+.018*sin(7.*t)*s*(1.-s);
 float recoil=.035*exp(-sq((t-21.653)/.054));
 float vert=mix(-.088,-.03,s)-.01*cos(t*1.5);
 float micro=.003*sin(t*11.)+.0017*sin(t*16.4);
 return vec2(right*(1.-a)-recoil+.002*sin(.92*T)+micro,vert*(1.-a)+.006+.007*cos(T*.85));
}
float pupilSize(){
 // light response, flaring dilated pupil during recognition then reflex contraction
 float s=.42-.058*smoothstep(18.72,20.4,T)+.091*smoothstep(21.04,21.54,T);
 return s-.098*smoothstep(21.79,22.36,T)+.051*smoothstep(22.61,23.8,T);
}