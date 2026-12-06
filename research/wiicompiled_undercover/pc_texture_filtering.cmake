# Invoked after pc_anisotropy.cmake, which supplies the decoded texture level count.
if(UC_PC_HOST)
    function(_uc_tf_replace old new)
        string(FIND "${_uc_video}" "${old}" first)
        string(FIND "${_uc_video}" "${old}" last REVERSE)
        if(first LESS 0 OR NOT first EQUAL last)
            message(FATAL_ERROR "Texture filtering anchor mismatch: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" result "${_uc_video}")
        set(_uc_video "${result}" PARENT_SCOPE)
    endfunction()
    _uc_tf_replace([=[#include "pc_anisotropy.h"]=] [=[#include "pc_anisotropy.h"
#include "pc_texture_filtering.h"]=])
    _uc_tf_replace([=[bool sampler_set[8];]=] [=[bool sampler_set[8];
bool uc_tf_upgraded[8]{};
bool uc_tf_logged=false;]=])
    _uc_tf_replace([=[        if (!sampler_set[m] || sampler_mode[m][0] != m0 || sampler_mode[m][1] != m1) {]=] [=[        const bool uc_tf_use=uc_tf::upgrade(uc_pc_settings.trilinear,uc_af_levels,m0,xf[0x1026],bp[0x00]);
        if (!sampler_set[m] || sampler_mode[m][0] != m0 || sampler_mode[m][1] != m1) {]=])
    _uc_tf_replace([=[            glSamplerParameteri(s, GL_TEXTURE_MIN_FILTER, minf[m0 >> 5 & 7]);]=] [=[            glSamplerParameteri(s, GL_TEXTURE_MIN_FILTER, uc_tf_use ? GL_LINEAR_MIPMAP_LINEAR : minf[m0 >> 5 & 7]);
            uc_tf_upgraded[m]=uc_tf_use;]=])
    _uc_tf_replace([=[            sampler_set[m] = true;
        }]=] [=[            sampler_set[m] = true;
        } else if(uc_tf_upgraded[m]!=uc_tf_use) {
            glSamplerParameteri(samplers[m],GL_TEXTURE_MIN_FILTER,uc_tf_use ? GL_LINEAR_MIPMAP_LINEAR : minf[m0 >> 5 & 7]);
            uc_tf_upgraded[m]=uc_tf_use;
        }
        if(uc_tf_use && !uc_tf_logged) {
            uc_tf_logged=true;
            rt_log("UC_TF applied=trilinear map=%d levels=%d",m,uc_af_levels);
        }]=])
    _uc_tf_replace([=[    glCreateSamplers(8, samplers);]=] [=[    glCreateSamplers(8, samplers);
    rt_log("UC_TF mode=%s",uc_pc_settings.trilinear?"trilinear":"original");]=])
endif()
