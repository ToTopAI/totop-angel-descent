in vec2 uv;
uniform sampler2D sampleFrame;
uniform float contribution;
out vec4 frag;
void main(){frag=texture(sampleFrame,uv)*contribution;}