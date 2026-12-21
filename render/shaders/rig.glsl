// Central joint frames. Axis +Z points away from the lens, towards the sun.
const float span=.6318;
const float D=1141.;
const float rads=.01745329252;
vec3 toLand(vec3 p){
 return vec3(p.x,.957571*p.y+.288198*p.z,-.288198*p.y+.957571*p.z);
}
vec3 landLocal(vec3 p){
 return vec3(p.x,.957571*p.y-.288198*p.z,.288198*p.y+.957571*p.z);
}
vec3 breast(){
 float u=U/4.25;
 return vec3(-1.52+3.11*u,154.6+3.4*sin(U*.733-.63)+8.7*u,1139.-9.87*u);
}
float sunPulse(){
 return .89+.46*exp(-sq((U-.68)/1.03))+.25*exp(-sq((U-3.34)/1.27));
}
vec3 bone(vec3 local,float bias){
 vec3 p=local;
 float side=mix(-1.,1.,smoothstep(-17.,17.,p.x));
 float z=length(p.xy);
 float ux=abs(p.x);
 // Three clavicles feed flexible elbows and a wrist with a lag at the tip.
 float upper=smoothstep(-21.,18.,p.y-.566*ux-6.);
 float lower=smoothstep(-17.,12.,-p.y-.37*ux-9.);
 float middle=max(0.,1.-upper-lower);
 float root=smoothstep(15.,124.,z);
 float tip=smoothstep(147.,449.,z);
 float phase=U-.398*tip+.093*side-.04*bias;
 float unfurl=smoothstep(-.46,3.72,phase);
 float beat=sin(phase*.93-.9);
 float settle=sin(.68*phase+.6);
 float high=mix(8.1,-3.64,unfurl)+.69*settle;
 float mid=mix(-8.86,4.06,unfurl)-1.32*settle;
 float low=mix(-9.18,3.78,unfurl)+.89*settle;
 float pitch=upper*high+middle*mid+lower*low;
 float pronate=side*root*(pitch+tip*(.41*beat+.79*settle));
 p.xy=rot(pronate*rads)*p.xy;
 // Fold the ribs in depth. The middle vanes lift a fraction before the outer tips.
 float fold=middle*mix(-27.,10.66,unfurl)+upper*mix(-19.6,6.81,unfurl)+lower*mix(-17.95,10.42,unfurl);
 float tipFold=(.83+tip*.77)*(.73+upper*.32)*cos(1.35*phase+1.1);
 float theta=(fold+tipFold*2.07)*rads*root;
 vec2 axis=normalize(vec2(side*(.64*(upper+lower)+middle),.749*upper+.063*middle-.83*lower)+vec2(.0001,0.));
 vec2 foldPos=vec2(dot(p.xy,axis),p.z);
 vec2 foldEnd=rot(-theta)*foldPos;
 p.xy+=axis*(foldEnd.x-foldPos.x);
 p.z=foldEnd.y;
 float flutter=sin(z*.037+side*1.3+T*1.16)+.78*cos(z*.061-1.3*T+4.*bias);
 p.z+=flutter*(.55+tip*1.25+bias*.73)*root;
 p.xy+=vec2(-axis.y,axis.x)*(.56*tip*flutter+bias*.48*sin(T*1.69+bias*13.42+z*.04));
 p.y+=root*side*1.49*cos(.95*U-.007*z);
 // Rotation of the entire breast about a separate yaw joint.
 p.xz=rot((2.42-1.11*U)*rads)*p.xz;
 p.yz=rot((1.05-.32*U)*rads)*p.yz;
 return p*span+breast();
}