// Each vane wraps a curved rachis and has an independently flexing tip.
// Indexed surface parameters. Negative rows are on the lower lid.
vec3 shaftPosition(float x,float row,float f,float id){
 float side=sign(row),k=abs(row)-1.;
 float a=opening(x);
 float k1=min(1.,k);
 float drift=.65*smoothstep(8.7,17.3,T)+.35*smoothstep(13.7,25.,T);
 float wingX=x+drift*.16;
 float toward=wingX*3.82;
 float v=side<0.?-1.:1.;
 float lift=.006*sin(T*.82+id*6.2+toward)+.013*sin(T*.56+id*3.7+x*6.23);
 float roll=(side>0.?.019:-.024)*cos(x*6.42+id*3.46+.38*T);
 float over=1.04+.08*sin(id*2.67+1.18+4.51*wingX)+.047*cos(id*2.77+.31*T+6.3*x);
 float offset=0.,width=.077;
 if(side>0.){
    width=k==0.?.112:k==1.?.089:k==2.?.071:.089;
    offset=k==0.?.0:k==1.?.151:k==2.?.276:k==3.?.388:.506;
 }else{
    width=k==0.?.097:k==1.?.067:.054;
    offset=k==0.?.0:k==1.?.151:.228;
    // The lower fan folds under the eye and tilts away from the observer.
    float tuck=a*(.346-.034*smoothstep(-.14,.17,x));
    offset*=1.-tuck;
    width*=1.-tuck;
 }
 width*=over;
 float c=width*.89+offset;
 float tip=.52+.083*cos(id*25.3+1.01);
 float freeEnd=smoothstep(-tip,.022,x);
 float thin=mix(.41,1.,freeEnd);
 if(k>.1){
    c+=roll+lift+.132*k*x*x*(side<0.?-1.:1.)+.057*x*cos(1.8*id+.4*T);
    width*=thin;
    if(k>=2. && side<0.)c-=(1.-freeEnd)*.098;
 }else c+=.20*lift;
 float edge=cutline(x,side);
 // The shape of a feather does not deform like a rubber eyelid. The outer feathers slide
 // over one another on an independent, slower arc, while those nearest the rim ride the orbicularis.
 float b=min(.72,k*.257);
 float bed=.068+rise(x)+.898*x+.13*x*x+side*(.052+a*.032);
 edge=mix(edge,bed,b);
 if(k>.5 && side<0.){
    edge=mix(edge,cutline(x,-1.)+.012+.022*sin(x*7.6+T*.55),a);
    c-=a*(k>1.?.058:.016);
    if(k>1.)width*=1.-.48*a;
 }
 if(k>=2. && side>0.){
   float f2=smoothstep(10.4,15.6,T);
   float taper=smoothstep(-.222+.054*(k-2.),-.072+.008*k,x+.009*cos(T*.47+id));
   float fold=f2*(1.-taper);
   c-=fold*(.0585+.092*(k-2.))+.054*a*(1.-taper);
   width*=1.-.65*fold;
 }
 float h=edge+side*c+f*width;
 h+=f*abs(f)*.085*width*sin(id*4.3+.76*T+12.9*x)+f*width*.031*cos(x*29.27+T*.43+id);
 // Curvature along the length, transverse camber and torsion relative to the shaft.
 float z=.835+k*.056+.008*side+.108*x*x+roll*.28+lift*.28;
 z+=.0147*f*f+.0068*f*sin(x*11.+id*3.167+T*.64)-.004*exp(-sq(f/.045));
 return vec3(h,z,width);
}
float travel(){return .0085*(T-13.5)+.083*smoothstep(8.5,16.9,T);}
