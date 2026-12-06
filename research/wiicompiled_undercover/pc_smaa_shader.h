#pragma once
#include <string>
namespace uc_smaa {
// Work in top-row-first coordinates for all intermediate textures. The final
// window pass alone flips Y, exactly as the reference XFB blit does.
inline std::string fragment(const char* reference,int pass) {
    std::string s=R"GLSL(#version 450 core
#define SMAA_GLSL_4 1
#define SMAA_PRESET_HIGH 1
uniform ivec4 uc_rect;
layout(location=15) uniform int uc_brightness;
#define SMAA_RT_METRICS vec4(1.0/vec2(uc_rect.zw),vec2(uc_rect.zw))
)GLSL";
    s+=reference;
    s+=R"GLSL(
layout(binding=0) uniform sampler2D uc_input;
layout(binding=1) uniform sampler2D uc_aux;
layout(binding=2) uniform sampler2D uc_search;
layout(location=0) out vec4 uc_output;
void main() {
    vec2 uv=(gl_FragCoord.xy-vec2(uc_rect.xy))/vec2(uc_rect.zw);
)GLSL";
    switch(pass) {
    case 0: s+=R"GLSL(
    vec4 offsets[3]; SMAAEdgeDetectionVS(uv,offsets);
    uc_output=vec4(SMAALumaEdgeDetectionPS(uv,offsets,uc_input),0.0,0.0);
)GLSL"; break;
    case 1: s+=R"GLSL(
    vec4 offsets[3]; vec2 pixcoord;
    SMAABlendingWeightCalculationVS(uv,pixcoord,offsets);
    uc_output=SMAABlendingWeightCalculationPS(uv,pixcoord,offsets,uc_input,uc_aux,uc_search,vec4(0.0));
)GLSL"; break;
    default: s+=R"GLSL(
    uv.y=1.0-uv.y;
    vec4 offset; SMAANeighborhoodBlendingVS(uv,offset);
    uc_output=SMAANeighborhoodBlendingPS(uv,offset,uc_input,uc_aux);
    if(uc_brightness>0 && uc_brightness!=100)
        uc_output.rgb=pow(clamp(uc_output.rgb,0.0,1.0),vec3(100.0/float(uc_brightness)));
)GLSL"; break;
    }
    s+="}\n";
    return s;
}
} // namespace uc_smaa
