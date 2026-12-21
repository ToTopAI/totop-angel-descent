#include "rig.glsl"
in vec2 uv;
uniform sampler3D tile;
out vec4 frag;
float cloud(vec3 v,float alt,float thick,float coverage){
  vec3 p=v*vec3(1.43,3.84,2.08);
  p+=vec3(.523,.128,.327)-vec3(.003,.0001,.001)*U;
  vec4 wx=textureLod(tile,p,0.);
  vec4 fine=textureLod(tile,p*3.78+.048*wx.g,0.);
  vec3 fw=textureLod(tile,p*13.62+.026*fine.g,0.).rgb;
  float q=.63*wx.r+.152*wx.a+.134*fine.a+.078*fine.g+.076*fw.r+.062*fw.g;
  return smoothstep(.532,.70,q+coverage-.21*sq((v.y-alt)/thick));
}
void main(){
 vec3 d=landLocal(ray(uv));
 vec2 a=d.xy/d.z;
 if(a.y>-.095 || a.y<-.325)discard;
 float u=a.x;
 vec3 sum=vec3(0.);
 float through=1.;
 float gate=inv(-.195,-.104,a.y)*smoothstep(-.301,-.243,a.y);
 if(gate<.001)discard;
 float source=exp(-sq((u-.031)/.113));
 float g=fract(jitter.y+52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
 vec3 sun=vec3(1.,.634,.392);
 // Thin lower cloud shelves become compressed as they recede to the horizon.
 for (int j=0;j<3;++j){
    float k=float(j);
    float centre=-.181-.033*k+.00246*cos(21.*u+2.14*k)+.00123*sin(34.*u-.3*k);
    centre+=.011*(fbm2(vec2(9.6*u+1.08*k,2.3*k+.019*U))-.5);
    float h=.034-.0075*k;
    float tilt=(a.y-centre)/h;
    if(abs(tilt)>2.27)continue;
    vec3 spot=vec3(a.x*(1.21+k*.33),centre+.058*tilt,.37+k*.35);
    float density=.0;
    float radiance=.0;
    float cover=-.061+.021*k-.05*exp(-sq((a.x+.034)/.102))+.128*(n2(vec2((a.x+.007*U)*9.7+1.31*k,.91*k+.46))-.5);
    for(int i=0;i<19;++i){
        float s=(float(i)+g-9.5)/9.5;
        spot.z=.37+k*.35+s*.074;
        float w=cloud(spot,centre,.058,cover-.173*sq(s));
        if(w<.007)continue;
        float opt=cloud(spot+vec3(.0035,.007,.014),centre,.058,cover-.173*sq(s+.187));
        opt+=cloud(spot+vec3(.011,.020,.034),centre,.058,cover-.173*sq(s+.421));
        float light=exp(-opt*2.31)*(.529+source*1.123)*(.62+sat(.4+.5*tilt));
        float x=1.-exp(-w*.46);
        radiance+=light*(1.-density)*x;
        density+=x*(1.-density);
    }
    float scatter=sat((k-.3)*.32);
    vec3 v=mix(vec3(.042,.059,.076),vec3(.143,.16,.183),scatter);
    v+=sun*(.028+.096*scatter)*source;
    sum+=through*(v*density+sun*radiance*.69);
    through*=1.-density;
 }
 frag=vec4(sum,(1.-through))*gate*.81;
}