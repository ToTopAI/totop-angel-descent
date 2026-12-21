in vec4 localP;
uniform vec4 bones[96];
out vec3 pos;
out vec3 color;
void main(){
 int i=4*gl_InstanceID;
 vec4 a=bones[i],b=bones[i+1],c=bones[i+2],d=bones[i+3];
 vec3 v=localP.xyz;
 float phase=b.w,glide=c.w,id=d.w;
 float part=localP.w;
 float flap=sin(phase);
 float force=cos(phase);
 float limb=.12+.98*flap-.07*force;
 float wrist=.19+1.115*sin(phase-.61)-.39*force;
 float f0=mix(limb,.056+.10*sin(T*6.1+id),glide);
 float f1=mix(wrist,.203+.14*cos(T*7.88+id),glide);
 float shade=.5;
 if(abs(part)==1.){
    float u=abs(v.x);
    float inner=min(u,.159),outer=max(0.,u-.159);
    float fold=(1.-glide)*sat(force+.30)*outer*.318;
    v.x=part*(inner*cos(f0)+outer*cos(f1)-fold);
    v.y+=inner*sin(f0)+outer*sin(f1)+v.z*.36*cos(phase*.999)*(1.-glide);
    v.z-=fold+.012*inner*force;
    shade=.4+.46*max(0.,.2-v.z*3.)+.23*cos(phase-.23);
 }else if(part==2.){
    v.y+=.013*sin(phase-1.);
    shade=.31;
 }
 vec3 p=a.xyz+(b.xyz*v.x+c.xyz*v.y+d.xyz*v.z)*a.w;
 pos=p;
 gl_Position=clip(p);
 color=vec3(.019,.02,.023)*shade*(.62+id*1.19);
}