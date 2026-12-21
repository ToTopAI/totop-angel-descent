out vec2 uv;
out float light;
out float nearD;
void main(){
 float i=float(gl_InstanceID)+1.;
 float t=T;
 float z=1.2+12.1*rnd(i*1.831);
 float phase=t*(.61+.56*rnd(i+.99))+12.37*rnd(i*.917);
 float x=(rnd(3.214*i)-.437)*9.2-.328*t+.237*cos(phase)+.067*sin(4.*phase);
 float y=(rnd(2.615*i)-.25)*9.73-.084*t+.093*sin(phase*1.9+.64)+.052*cos(2.89*phase+i);
 vec3 p=vec3(x,y,z+.139*sin(phase*1.882));
 vec4 ndc=clip(p);
 float depth=ndc.w;
 nearD=inv(.48,8.13,depth);
 float size=(.58+1.18*rnd(i*31.88)+nearD*nearD*5.66)*max(.43,scale);
 float beam=exp(-sq((y+x*.72-z*.173)/.95));
 float spark=pow(sat(.44+.53*sin(phase+i*.63)),4.7);
 float fade=inv(3.74,5.68,t)*smoothstep(.61,2.14,depth);
 light=(.024+.53*beam)*(.21+.73*spark)*fade*(1.-.76*nearD);
 uv=vec2[](vec2(-1,-1),vec2(1,-1),vec2(-1,1),vec2(-1,1),vec2(1,-1),vec2(1,1))[gl_VertexID];
 ndc.xy+=2.*uv*size*depth/res;
 gl_Position=ndc;
}