#include "skyspace.glsl"
#include "wingmath.glsl"
in vec2 uv;
out vec4 frag;
uniform sampler2D irisPhoto;
uniform sampler2D skyPlate;
uniform sampler3D tile;
const vec2 plateSize=vec2(936.,1664.);
vec3 atlas(vec2 uv){return textureLod(irisPhoto,uv/plateSize,.15).rgb;}
vec3 irisPigment(vec2 ip,float r,float p){
 float a=atan(ip.y,ip.x);
 float q=sat((r-p)/(1.-p));
 vec2 radial=ip/max(.0001,r);
 float at=mix(.397,1.,q);
 // Reference pigment in polar coordinates. Project through the animated cornea before
 // resolving the source arcs. Reflect from clean quadrants where the study was occluded.
 vec2 uv=vec2(438.,665.)+vec2(398.,371.)*vec2(radial.x,-radial.y)*at;
 float top=smoothstep(585.,650.,uv.y+.42*uv.x)*smoothstep(339.,389.,uv.y);
 float right=1.-smoothstep(553.,707.,uv.x)*smoothstep(347.,477.,uv.y)*inv(688.,751.,uv.y);
 float bottom=inv(1140.,1203.,uv.y+.47*uv.x);
 float left=1.-inv(176.,319.,uv.x)*smoothstep(715.,887.,uv.y);
 float live=top*right*bottom*left;
 float fold=cos(3.*a+.16*n2(ip*5.)+.13*sin(13.*a));
 float b=-.482+.161*fold;
 float c=2.94+.281*cos(5.*a+.17*cos(9.*a));
 // Keep fibres continuous through the reflected sector instead of repeating a polar band.
 float replacement=3.088+.73*a+.052*sin(a*5.4+3.02)-.052*(at-.56)+.039*(n2(ip*7.)-.5);
 c=mix(c,clamp(replacement,2.78,3.54),inv(.385,.817,abs(a-.131)));
 b=mix(b,-.528+.233*sin(.6-2.86*a)+.002*cos(12.*a),inv(.333,.733,abs(a-.187)));
 vec2 alt=vec2(438.,665.)+vec2(398.,365.)*vec2(cos(c),-sin(c))*at;
 vec2 alt2=vec2(438.,665.)+vec2(391.,361.)*vec2(cos(b),-sin(b))*at;
 float blend=fbm2(radial*3.8+1.37*at);
 vec3 fallback=mix(atlas(alt)*vec3(1.156,1.39,1.354),atlas(alt2)*vec3(.858,.786,.749),.55*blend);
 vec3 pigment=mix(fallback,atlas(uv),live);
 float bright=inv(.133,.435,textureLod(irisPhoto,uv/plateSize,2.81).b);
 pigment=mix(fallback,pigment,bright);
 // A thin second layer of striated connective fibres under the moving iris.
 vec2 dir=normalize(radial+.033*(vec2(n2(ip*18.),n2(ip*17.+.42))-.5));
 float thread=n2(dir*157.+vec2(.84*r,.47*r));
 float sparkle=n2(dir*317.+2.36*r);
 float pulse=textureLod(tile,vec3(dir*.71,q*.21),0.).a;
 float pits=inv(.28,.54,blend)*(1.-smoothstep(.077,.55,q));
 vec3 base=unpackSRGB(pigment)*vec3(1.41,1.25,1.16)*(.88+.41*thread);
 base+=vec3(.32,.135,.029)*(.16+.59*sparkle)*max(0.,pulse-.45)*(.75+.25*thread);
 float stria=.5*n2(dir*613.+vec2(4.*r,3.*r))+.5*n2(dir*839.+7.*r);
 base*=1.01+.095*(stria-.50)+.095*(sparkle-.5)-.58*pits;
 base*=.47+.53*smoothstep(0.,.119,q);
 base*=1.-.73*smoothstep(.898,1.,q);
 base*=.79+.34*pow(sin(q*pi*.999),.43);
 return base;
}
void main(){
 vec3 dir=toSky(ray(uv));
 if(dir.z<.55||T<16.23||T>=23.75)discard;
 vec2 p=dir.xy/dir.z;
 float a=opening(p.x);
 float top=cutline(p.x,1.);
 float bottom=cutline(p.x,-1.);
 float rim=min(top-p.y,p.y-bottom);
 if(rim<-.045 || a<.012)discard;
 vec3 c=eyeCore();float R=.404;
 float b=dot(c,dir);
 float d=b*b-dot(c,c)+R*R;
 if(d<-.055)discard;
 vec3 hit=(b-sqrt(max(.00001,d)))*dir;
 vec3 n=normalize(hit-c);
 vec3 view=-dir;
 vec2 ga=watch();
 vec3 axis=normalize(normalize(-c)+vec3(ga,0.));
 vec3 ex=normalize(cross(axis,vec3(0,1,0)));
 vec3 ey=cross(ex,axis);
 vec3 inc=refract(dir,n,1./1.36);
 float entry=dot(axis,n);
 float advance=(.816-entry)/min(-.03,dot(axis,inc));
 vec3 inner=n+inc*clamp(advance,-.14,.29);
 vec2 ip=vec2(dot(ex,inner),dot(ey,inner))/.53;
 float r=length(ip);
 float q0=r+.0036*(fbm2(ip*31.)-.5);
 float pr=pupilSize();
 float rHash=n2(normalize(ip+.0001)*267.);
 float bright=dot(n,normalize(vec3(.29,-.92,-.38)));
 float lidTop=max((top-p.y),.0);float lidBot=max((p.y-bottom),.0);
 float upper=.31+.69*smoothstep(.0,.221,lidTop);
 float opacity=smoothstep(.065,.68,a);
 vec3 base=vec3(.29,.241,.191);
 float vessel=fbm2(ip*20.+vec2(.07,1.)*fbm2(ip*16.));
 float veins=exp(-abs(vessel-.49)*157.);
 base*=mix(vec3(1.),vec3(1.,.57,.26),veins*.29);
 base*=.42+.58*smoothstep(1.,1.23,r);
 base*=.79+.22*n2(ip*7.)+.115*vessel;
 vec3 tissue=irisPigment(ip,r,pr);
 base=mix(tissue,base,smoothstep(.983,1.022,q0));
 base*=mix(vec3(.64,.613,.59),vec3(1.32,1.17,1.04),sat(.1+bright*.92));
 base+=vec3(.716,.253,.041)*(.13+.68*rHash)*pow(sat(bright),3.5)*smoothstep(.42,.85,r)*inv(.89,1.,r);
 base*=upper;
 base*=.09+.91*smoothstep(-.008,.042,rim);
 base*=.75+.25*smoothstep(.0,.03,lidBot);
 base=mix(vec3(.0016,.00144,.00136),base,smoothstep(pr-.005,pr+.007,q0));
 float ca=sat(dot(view,n));
 vec3 cover=normalize(n+.224*axis*inv(.67,1.1,r));
 vec3 refl=reflect(dir,cover);
 vec2 en=vec2(refl.x*.461+.501,refl.y*.496+.501);
 vec3 mirror=textureLod(skyPlate,clamp(en,vec2(.01),vec2(.99)),0.).rgb;
 float fres=.005+.093*pow(1.-ca,3.4);
 float reflShade=smoothstep(.039,.138,lidTop)*smoothstep(.00,.072,lidBot);
 // Clouds reflected by the outer tear film. Sky detail and iris travel at different rates.
 vec2 diff=refl.xy-vec2(.32,.179)-.87*ga;
 vec2 ref=vec2(116.,139.)+vec2(-465.,-494.)*(diff+vec2(.015*(T-21.),0.));
 ref+=18.*(textureLod(tile,vec3(diff,.6),1.).ra-.5);
 vec3 reflection=unpackSRGB(atlas(clamp(ref,vec2(1.),vec2(471.,357.))));
 float lobe=gel(diff,vec2(.001,-.005),vec2(.172,.149));
 float l2=gel(diff,vec2(.019,.021),vec2(.051,.059));
 float shine=(.61*lobe+1.73*l2)*(.58+.45*fbm2(47.*refl.xy));
 vec2 lu=refl.xy-vec2(.627,.24);
 float shin=exp(-103.*dot(lu,lu))+.18*exp(-29.*dot(lu,lu));
 float rimFlare=exp(-abs(rim-.005)*256.);
 vec3 light=vec3(1.,.793,.581);
 base+=fres*(mirror*1.34+.37*pow(sat(.43+refl.y),1.21)*light)*reflShade;
 base+=light*shin*reflShade*.43*(.19+.98*fbm2(refl.xy*37.));
 base+=(reflection*.96+.034*light)*reflShade*shine;
 base+=.11*light*rimFlare*sat(bright+.137);
 base=base*opacity+vec3(.025,.019,.014)*(1.-opacity*.75);
 float mist=.012+.24*inv(.13,.73,ca);
 base=mix(base,vec3(.171,.154,.138),mist);
 frag=vec4(base,1.);
}