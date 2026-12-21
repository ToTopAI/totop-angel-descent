#include "wingmath.glsl"
#include "skyspace.glsl"
in vec3 eyeDir;
in vec3 secondary;
in vec3 loc;
in vec4 ax;
uniform sampler3D tile;
uniform sampler2D quartz;
vec4 keratin(float shaft,float f,float id,float width) {
 // Untwist the measured rachis centreline and separate albedo, transmission
 // and local occlusion. Positions move with the feather material, not the camera.
 float s=shaft+.052*cos(id*3.54);
 float u=abs(f);
 float x=400.+988.*s;
 x=736.-abs(736.-x);
 x=79.+abs(79.-x);
 float rachis=720.946-.75422*x-.00012626*x*x;
 float w=f<0.?122.+.148*(x-203.):min(88.,min(rachis-16.,abs(rachis-296.)+.16*x));
 float y=rachis-f*w-6.73*sign(f);
 if(f>0.){
   x=clamp(x,108.,612.);
   y=720.946-.75422*x-.00012626*x*x-7.-f*min(70.,max(21.,506.-x*.8));
 }
 vec2 p=vec2(x,y);
 vec2 weave=vec2(n2(vec2(50.*s,f*5.3)),n2(vec2(22.*s,f*9.4)))-.5;
 p+=weave*(1.52+2.*u)+6.5*u*vec2(sin(id+11.*s),.51*cos(id+16.*s));
 p/=vec2(873.,1552.);
 vec3 albedo=textureLod(quartz,p,.17).rgb;
 vec3 median=textureLod(quartz,p,4.56).rgb;
 float bright=smoothstep(.713,.936,albedo.r)*inv(.75,.99,median.r);
 vec3 v=clamp((albedo+.18)/(median+.18),vec3(.73),vec3(1.31));
 v*=mix(vec3(1.),clamp((median+.17)/vec3(.701,.653,.61),vec3(.84),vec3(1.23)),.43);
 return vec4(mix(vec3(1.),v,smoothstep(.02,.238,u)),bright);
}
out vec4 frag;
float grain(vec2 v){return texture(tile,vec3(v,.72)).a;}
float ridge(float k,float s){return exp(-sq(k/s));}
void main(){
 float x=ax.x, f=ax.y, row=ax.z;
 float k=abs(row)-1., side=sign(row);
 float id=row+4.+secondary.y, w=ax.w;
 float a=opening(loc.x/loc.z);
 vec2 proj=loc.xy/loc.z;
 float lighting=smoothstep(10.,15.85,T);
 float u=abs(f);
 float fa=sign(f);
 float off=id*.791+fa*.157;
 float addr=x+off;
 // Asymmetric herringbone in material coordinates. Neighbouring groups of barbs stick
 // together for most of their length and part toward the outer edge.
 vec2 pos=vec2(addr,u*w);
 float flex=.08*sin(addr*11.)+.183*sin(id*5.04+fa);
 float start=addr+(.807+flex-.076*fa)*pos.y;
 float swell=.0067*fbm2(vec2(start*36.,u*3.23));
 float curl=.0027*fbm2(vec2(start*119.,u*3.93));
 float stem=start+w*(.138*u+.073*u*u*u+.057*sin(6.*u+1.9*id))*u+swell+curl;
 float cl=n2(vec2(stem*87.,id));
 float strand=stem+.00091*fbm2(vec2(stem*234.,u*7.87+id))+.00032*n2(vec2(stem*740.,u*21.));
 float bundle=n2(vec2(strand*268.,1.175*u+id*11.));
 float fine=n2(vec2(strand*861.,u*2.79+id*14.));
 float hair=n2(vec2(strand*1917.,u*8.7));
 float fibril=n2(vec2(strand*3411.,u*11.21+id));
 float notch=n2(vec2(strand*80.2,id*1.58));
 float tear=pow(smoothstep(.51,.92,bundle),3.)*(.26+.66*notch)*smoothstep(.38,.93,u);
 float barber=.063*(cl-.4)+.015*(fine-.36)+.007*(hair-.4)+.006*(fibril-.54);
 float limit=.962+.058*(notch-.5)+barber+.028*sin(34.*addr+id)+.018*cos(55.*addr+id*4.32);
 limit-=.057*tear+.032*pow(1.-bundle,4.);
 float outer=u/limit;
 if(outer>1.055)discard;
 float coverage=1.-smoothstep(.928,1.051,outer);
 float notch2=inv(.019,.06,abs(fine-.17))*smoothstep(.79,1.,outer)*smoothstep(.6,.83,hair);
 coverage*=1.-.97*notch2;
 if(coverage<.02)discard;
 vec3 n=normalize(cross(dFdx(loc),dFdy(loc)));
 if(n.z>0.)n=-n;
 vec3 sunlight=normalize(vec3(.82,.89,-.38));
 float cLight=dot(n,sunlight);
 float crease=.68+.53*cl+.41*(bundle-.5)+.33*(fine-.5)+.16*(hair-.5)+.11*(fibril-.5);
 float sh=.18*pow(inv(.015,.196,abs(bundle-.15)),2.)+.18*inv(.002,.141,fine)+.17*inv(.01,.156,hair);
 crease*=1.-sh;
 float camber=.152+.87*smoothstep(.0,1.1,u);
 float variation=.84+.24*fbm2(vec2(x*9.,f*1.41+id*3.27));
 float albedo=(.631+.473*crease)*variation;
 vec4 detail=keratin(x-.126-.069*secondary.y,f,id,w);
 vec3 quill=detail.rgb;
 float fall=1.-.38*smoothstep(0.,1.,k/3.);
 float socket=inv(.0,1.,k)*a*sat(1.-pow(abs(proj.x)*3.,1.7));
 vec3 cool=vec3(.168,.169,.176);
 vec3 cream=vec3(.416,.369,.313);
 vec3 tint=mix(cool,cream,sat(.18+.45*cLight+.328*camber+.24*cl));
 float flankLight=.75+.32*pow(sat(.53+.38*cLight+.22*crease),3.);
 float chamfer=1.-.28*exp(-sq((f+.075)/.28));
 float underside=side<0.?1.:.84;
 float shadow=1.;
 if(k>.14){
    // Contact shadows under the overlying vane.
    float fold=f*side;
    shadow=.41+.59*smoothstep(-.58,.68,fold+.14*sin(22.*addr+T*.41));
    shadow*=1.-.27*exp(-sq((fold+.67)/.221));
 }
 float angle=.845+.137*sin(id*3.412+fa*.39);
 vec3 base=tint*albedo*fall*flankLight*chamfer*shadow*underside*angle;
 float sm=fbm2(vec2(addr*4.91,2.1*f+id));
 vec3 warm=vec3(1.,.611,.298);
 // Semi-transparent keratin: direct transmission is greatest where the vane starts to fray.
 float slit=abs(proj.x-.071-.013*sin(wtime()*.67)-proj.y*.471);
 float direct=.24+1.46*ridge(slit,.128)+.64*ridge(slit,.27);
 direct*=.47+1.14*fbm2(vec2(7.5*addr+id,1.24+f*.45));
 direct*=.27+.9*sm;
 float trans=.042+pow(sat(outer*.98),5.)*.328;
 trans+=.2*tear+.043*max(0.,fine+cl-.91);
 float leading=fa<0.?1.:.29;
 if(side<0. && k<.5)leading+=.52*socket;
 float back=direct*(.22+.78*lighting)*leading;
 base+=warm*back*trans*(.22+.82*crease);
 float sparkle=pow(sat(.36*cl+.31*hair+.25*fine+.23*fibril),3.13);
 float crack=.023*pow(outer,2.)+.43*pow(sat(outer),11.4);
 float glint=(.072+1.13*sparkle+.91*tear)*crack;
 glint*=.43+.78*n2(vec2(36.*addr,id));
 base*=pow(quill,vec3(2.17));
 base+=warm*detail.a*detail.a*back*.58;
 float strands=fbm2(vec2(stem*142.,3.3*u+.79));
 float ridges=(.94+.44*(strands-.5)+.16*(notch-.5));
 base*=ridges;
 base+=warm*direct*leading*pow(sat(outer),4.)*inv(.34,.62,strands)*.368;
 base+=warm*direct*(.055+.15*smoothstep(.39,.87,sm))*(.37+.63*abs(f))*lighting;
 float seamBeam=ridge(proj.y-.924*proj.x+.068-rise(proj.x)*.34,.019+.023*abs(proj.x));
 base+=.92*warm*direct*seamBeam*(.12+.81*sm)*inv(.015,.49,a)*lighting;
 base+=warm*back*glint*1.86;
 float rachisWidth=mix(.014,.036,smoothstep(-.34,.67,x));
 if(secondary.y>.1)rachisWidth*=.68*max(0.,smoothstep(.07,.29,secondary.x));
 float d=f/max(.0001,rachisWidth);
 vec3 rachis=vec3(.443,.292,.176)*(.58+.32*shadow+.2*cl)*(1.-.5*smoothstep(-.8,.6,-d));
 rachis+=vec3(.62,.531,.41)*ridge(d-.37,.23)*(.11+.75*direct);
 base*=.69+.31*smoothstep(-2.,-.37,d)+.31*inv(-4.84,-1.98,d);
 base=mix(base,rachis*fall,.74*ridge(d,.83));
 base*=1.-.17*ridge(d-1.5,1.38);
 float fres=pow(1.-sat(dot(n,-eyeDir)),2.);
 base+=vec3(.27,.285,.292)*fres;
 // Moving cloud shadows and a wash of atmospheric scattering down the optical path.
 float shade=textureLod(tile,vec3(proj.xy*1.64-vec2(.0212,.005)*T,.23),1.).r;
 base*=.52+.786*shade;
 float beam=exp(-sq((proj.x-.062-proj.y*.52)/.28));
 base+=vec3(1.,.883,.78)*.034*beam;
 base*=1.-.31*(1.-smoothstep(-.235,-.04,proj.y));
 base*=1.-.24*socket*smoothstep(.31,.98,outer);
 base+=warm*direct*(.28+1.09*cl)*pow(sat(outer),7.3)*socket;
 base*=1.-.20*smoothstep(.56,.92,fbm2(vec2(x*11.+id,u+.9)));
 base*=.46+.54*lighting;
 base=mix(base,vec3(.135,.154,.184),.125+.139*k*.273+.31*(1.-lighting));
 if(secondary.y>.1){
    float s=secondary.x,r=secondary.y;
    float blade=sin(pi*s);
    float fringe=.63+.79*smoothstep(.61,1.,outer);
    base*=.87+.18*blade+.13*detail.a;
    base+=vec3(.021,.016,.015)*blade*fringe;
    base+=warm*direct*inv(.0,.28,s)*(.047+.107*crease);
    float variation=smoothstep(.02,.34,s);
    float rimDust=1.-smoothstep(.764,1.035,outer+.14*(notch-.5)+.19*(bundle-.5));
    float value=inv(.67,.87,abs(f)+.18*cl);
    base*=.79+.14*sm+.109*value;
    base+=warm*pow(max(0.,cl-.33),2.27)*.22;
    coverage*=smoothstep(.002,.138,s)*inv(.72,.953,s)*(.57+.21*sm)*(.36+.64*rimDust);
 }
 if(coverage<.018)discard;
 frag=vec4(base,coverage);
}