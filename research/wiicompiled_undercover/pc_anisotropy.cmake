# Invoked after PC host and draw-state patches, within the pinned video.cpp pipeline.
if(UC_PC_HOST)
    function(_uc_af_replace old new)
        string(FIND "${_uc_video}" "${old}" first)
        string(FIND "${_uc_video}" "${old}" last REVERSE)
        if(first LESS 0 OR NOT first EQUAL last)
            message(FATAL_ERROR "Anisotropic filtering anchor mismatch: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" result "${_uc_video}")
        set(_uc_video "${result}" PARENT_SCOPE)
    endfunction()
    _uc_af_replace([=[#include "pc_settings.h"]=] [=[#include "pc_settings.h"
#include "pc_anisotropy.h"]=])
    _uc_af_replace([=[bool sampler_set[8];]=] [=[bool sampler_set[8];
uc_af::State uc_af_state;
bool uc_af_logged=false;]=])
    _uc_af_replace([=[        GLuint name = 0;
        if (map_src[m] >> 32) {]=] [=[        GLuint name = 0;
        int uc_af_levels=0;
        if (map_src[m] >> 32) {]=])
    _uc_af_replace([=[            if (it != texs.end()) name = it->second.name;]=] [=[            if (it != texs.end()) {
                name = it->second.name;
                if(name) uc_af_levels=it->second.levels;
            }]=])
    _uc_af_replace([=[            sampler_set[m] = true;
        }]=] [=[            sampler_set[m] = true;
        }
        if(uc_af_state.effective>1.0f) {
            uc_af_state.update(unsigned(m),uc_af::eligible(uc_af_levels,m0,xf[0x1026],bp[0x00]),[&](float v) {
                // GL_TEXTURE_MAX_ANISOTROPY_EXT/ARB (identical token).
                glSamplerParameterf(samplers[m],0x84FEu,v);
                if(v>1.0f && !uc_af_logged) {
                    uc_af_logged=true;
                    rt_log("UC_AF applied=%.1f map=%d levels=%d",v,m,uc_af_levels);
                }
            });
        }]=])
    _uc_af_replace([=[    glCreateSamplers(8, samplers);]=] [=[    glCreateSamplers(8, samplers);
    if(uc_pc_settings.anisotropy>1 &&
       (SDL_GL_ExtensionSupported("GL_EXT_texture_filter_anisotropic") ||
        SDL_GL_ExtensionSupported("GL_ARB_texture_filter_anisotropic"))) {
        auto get_float=reinterpret_cast<PFNGLGETFLOATVPROC>(SDL_GL_GetProcAddress("glGetFloatv"));
        if(get_float) {
            GLfloat maximum=1.0f;
            get_float(0x84FFu,&maximum); // GL_MAX_TEXTURE_MAX_ANISOTROPY_EXT/ARB
            uc_af_state.effective=uc_af::limit(uc_pc_settings.anisotropy,maximum);
        }
    }
    rt_log("UC_AF requested=%d effective=%.1f",uc_pc_settings.anisotropy,uc_af_state.effective);]=])
endif()
