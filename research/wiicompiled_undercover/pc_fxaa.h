#pragma once
#include <stdexcept>
#include <string_view>

namespace uc_fxaa {
inline bool parse(std::string_view value) {
    if(value=="off") return false;
    if(value=="fxaa") return true;
    throw std::runtime_error("expected off or fxaa");
}
// Independent, lightweight FXAA-style directional edge filter. The input is
// the final top-row-first XFB, not the EFB or any guest texture. Sample at
// output pixel spacing, with a source-texel minimum to cover upscaled edges.
inline constexpr const char* fragment=R"GLSL(#version 450 core
layout(binding=0) uniform sampler2D source_image;
uniform ivec4 output_rect;
layout(location=15) uniform int uc_brightness;
layout(location=16) uniform int uc_brightness_only;
vec4 uc_adjust(vec4 c) {
    if(uc_brightness<=0 || uc_brightness==100) return c;
    return vec4(pow(clamp(c.rgb,0.0,1.0),vec3(100.0/float(uc_brightness))),c.a);
}
layout(location=0) out vec4 result;
float luminance(vec3 c) { return dot(c,vec3(0.299,0.587,0.114)); }
vec3 sample_rgb(vec2 uv) { return textureLod(source_image,uv,0.0).rgb; }
void main() {
    vec2 pixel=(gl_FragCoord.xy-vec2(output_rect.xy))/vec2(output_rect.zw);
    vec2 uv=vec2(pixel.x,1.0-pixel.y);
    vec2 step_uv=max(1.0/vec2(output_rect.zw),1.0/vec2(textureSize(source_image,0)));
    vec4 center=textureLod(source_image,uv,0.0);
    if(uc_brightness_only!=0) { result=uc_adjust(center); return; }
    float lc=luminance(center.rgb);
    float nw=luminance(sample_rgb(uv+step_uv*vec2(-1,-1)));
    float ne=luminance(sample_rgb(uv+step_uv*vec2( 1,-1)));
    float sw=luminance(sample_rgb(uv+step_uv*vec2(-1, 1)));
    float se=luminance(sample_rgb(uv+step_uv*vec2( 1, 1)));
    float lo=min(lc,min(min(nw,ne),min(sw,se)));
    float hi=max(lc,max(max(nw,ne),max(sw,se)));
    if(hi-lo<max(0.045,hi*0.15)) { result=uc_adjust(center); return; }
    vec2 gradient=vec2(ne+se-nw-sw,sw+se-nw-ne);
    float magnitude=max(abs(gradient.x),abs(gradient.y));
    if(magnitude<0.015) { result=uc_adjust(center); return; }
    vec2 tangent=vec2(-gradient.y,gradient.x)/magnitude;
    vec2 offset=tangent*step_uv;
    vec3 narrow=(sample_rgb(uv-offset*0.5)+sample_rgb(uv+offset*0.5))*0.5;
    vec3 wide=narrow*0.5+(sample_rgb(uv-offset*1.5)+sample_rgb(uv+offset*1.5))*0.25;
    float lw=luminance(wide);
    vec3 filtered=(lw<lo || lw>hi)?narrow:wide;
    result=uc_adjust(vec4(mix(center.rgb,filtered,0.75),center.a));
}
)GLSL";
} // namespace uc_fxaa
