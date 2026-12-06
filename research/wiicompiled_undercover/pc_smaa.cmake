# Host-only SMAA 1x, after FXAA and before later presentation hooks.
if(UC_PC_HOST)
    function(_uc_smaa_replace old new)
        string(FIND "${_uc_video}" "${old}" first)
        string(FIND "${_uc_video}" "${old}" last REVERSE)
        if(first LESS 0 OR NOT first EQUAL last)
            message(FATAL_ERROR "SMAA patch anchor mismatch: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" result "${_uc_video}")
        set(_uc_video "${result}" PARENT_SCOPE)
    endfunction()
    # Embed the licensed reference source at configure time. No runtime files,
    # network requests or external shader compiler needed. Split long literals.
    set(_uc_smaa_source "${CMAKE_CURRENT_LIST_DIR}/third_party/smaa/SMAA.hlsl")
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${_uc_smaa_source}")
    file(READ "${_uc_smaa_source}" _uc_smaa_text)
    string(FIND "${_uc_smaa_text}" ")UC_SMAA\"" _uc_smaa_delim)
    if(NOT _uc_smaa_delim EQUAL -1)
        message(FATAL_ERROR "SMAA raw-string delimiter conflict")
    endif()
    string(LENGTH "${_uc_smaa_text}" _uc_smaa_len)
    set(_uc_smaa_embed "#pragma once\ninline constexpr char uc_smaa_reference[] =\n")
    set(_uc_smaa_pos 0)
    while(_uc_smaa_pos LESS _uc_smaa_len)
        string(SUBSTRING "${_uc_smaa_text}" ${_uc_smaa_pos} 8192 _uc_smaa_chunk)
        string(APPEND _uc_smaa_embed "R\"UC_SMAA(${_uc_smaa_chunk})UC_SMAA\"\n")
        math(EXPR _uc_smaa_pos "${_uc_smaa_pos}+8192")
    endwhile()
    string(APPEND _uc_smaa_embed ";\n")
    file(CONFIGURE OUTPUT "${CMAKE_CURRENT_BINARY_DIR}/pc_smaa_reference.h" CONTENT "${_uc_smaa_embed}" @ONLY)
    _uc_smaa_replace([=[#include "pc_fxaa.h"]=] [=[#include "pc_fxaa.h"
#include "pc_smaa_shader.h"
#include "pc_smaa_reuse.h"
#include "pc_smaa_reference.h"
#include "third_party/smaa/Textures/AreaTex.h"
#include "third_party/smaa/Textures/SearchTex.h"]=])
    _uc_smaa_replace([=[void present() {]=] [=[#include "pc_smaa_renderer.h"
void present() {]=])
    _uc_smaa_replace([=[    copy_prog = link(FULLSCREEN_VS, COPY_FS);]=] [=[    uc_smaa_ready=uc_smaa_init();
    rt_log("UC_SMAA requested=%d effective=%d",int(uc_pc_settings.smaa),int(uc_smaa_ready));
    if(uc_smaa_ready) rt_log("UC_SMAA_REUSE enabled=%d",int(uc_smaa_reuse_enabled));
    copy_prog = link(FULLSCREEN_VS, COPY_FS);]=])
    _uc_smaa_replace([=[        if(uc_fxaa_program && uc_fxaa_sampler && uc_fxaa_rect>=0 && t.name && t.w>0 && t.h>0 && dw>0 && dh>0) {]=] [=[        if(uc_smaa_present(t.name,t.uc_generation,t.w,t.h,dx,dy,dw,dh)) {
            // Complete final window pass; original blit is fallback only.
        } else if(uc_fxaa_program && uc_fxaa_sampler && uc_fxaa_rect>=0 && t.name && t.w>0 && t.h>0 && dw>0 && dh>0) {]=])
endif()
