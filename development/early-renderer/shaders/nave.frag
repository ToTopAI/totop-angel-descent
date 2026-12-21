in vec2 uv;
in vec3 wp;
in vec3 no;
uniform sampler2D wall;
out vec4 col;
void main(){
 vec4 rgba=texture(wall,uv);
 if(rgba.a<.04)discard;
 vec3 orig=unpackSRGB(rgba.rgb);
 vec3 n=normalize(no);
 float sunRake=dot(n,normalize(vec3(.79,.41,-.18)));
 float l=lum(orig);
 float sweepX=wp.x*.058+wp.y*.004+0.18*n2(wp.xy*.032);
 float shade=smoothstep(7.69,8.87,T-sweepX);
 float sunshine=smoothstep(12.24,14.58,T+.07*wp.x+.005*wp.y);
 // Weight the existing direct golden component by the approaching shadow front
 float spec=smoothstep(.06,.35,orig.r-orig.b);
 vec3 bounce=mix(vec3(.97,1.01,1.02),vec3(.33,.46,.63),shade);
 vec3 reflected=mix(orig,vec3(l),shade*(.21+.32*spec));
 vec3 lighting=reflected*bounce;
 float s=dot(n,normalize(vec3(.9,.25,-.15)));
 lighting*=1.+.14*s+.07*sunRake;
 lighting*=1.-.61*spec*shade;
 // The sun slips between two banks of feathers
 float rays=n2(vec2(wp.x*.14-wp.y*.011-.19*T,wp.y*.019+.02*T));
 float rim=pow(max(.0,dot(n,normalize(vec3(.95,.27,.16)))),1.3);
 lighting+=sunshine*orig*vec3(1.7,1.06,.55)*(.17+.77*spec+.22*rim)*(.37+.8*rays);
 lighting+=vec3(1.0,.6,.31)*.028*sunshine*rim*rim;
 // glass transmission catches the light on passing
 vec2 panel=(uv*vec2(928.,3192.)-vec2(372.,1200.))/vec2(174.,154.);
 float rose=inv(.89,1.,length(panel))*smoothstep(.012,.09,rgba.b-rgba.r);
 lighting+=rose*orig*vec3(.40,.77,1.)*(.75+.93*exp(-sq((T-4.64)/.44)));
 // Air light is stronger on the distant openwork finial
 lighting+=vec3(.006,.008,.011)*smoothstep(26.,176.,wp.y)*(.92+sunshine*.25);
 lighting*=1.-.085*smoothstep(17.,19.3,T);
 col=vec4(max(lighting,vec3(.00002)),rgba.a);
}