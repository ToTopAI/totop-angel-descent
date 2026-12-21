vec3 valleyTint=vec3(1.,.657,.362);
float paintLight(vec3 p){
 float shift=-.17+.09*U;
 float near=p.x-p.z*.018;
 float x=near+shift+.036*sin(5.*p.z+.47*U);
 float t=fbm2(vec2(2.11*x,.63*p.z-.048*U));
 float direct=exp(-sq(x/(.09+p.z*.056)))+.66*exp(-sq((x+.131*p.z)/(.034*p.z)))+.43*exp(-sq((x-.156*p.z)/(.015*p.z)));
 return (.62+1.18*t)*direct*(.76+.21*sin(.73*U+.69));
}
vec3 haze(vec3 c,vec3 p,float sun){
 float r=length(p-cp);
 vec3 air=mix(vec3(.158,.184,.213),vec3(.61,.441,.291),.35*sun);
 float T=1.-exp(-max(0.,r-2.4)*.0121);
 c=mix(c,air,T*.51);
 c+=valleyTint*.014*sun*(.21+.79*smoothstep(4.,18.,r));
 return c;
}