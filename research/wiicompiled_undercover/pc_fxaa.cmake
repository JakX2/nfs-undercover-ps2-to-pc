# Final XFB presentation only. Run after PC host and GL draw-state patches.
if(UC_PC_HOST)
    function(_uc_fxaa_replace old new)
        string(FIND "${_uc_video}" "${old}" first)
        string(FIND "${_uc_video}" "${old}" last REVERSE)
        if(first LESS 0 OR NOT first EQUAL last)
            message(FATAL_ERROR "FXAA patch anchor mismatch: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" result "${_uc_video}")
        set(_uc_video "${result}" PARENT_SCOPE)
    endfunction()
    _uc_fxaa_replace([=[#include "pc_settings.h"]=] [=[#include "pc_settings.h"
#include "pc_fxaa.h"]=])
    _uc_fxaa_replace([=[GLuint copy_prog;]=] [=[GLuint copy_prog;
GLuint uc_fxaa_program=0, uc_fxaa_sampler=0;
GLint uc_fxaa_rect=-1;]=])
    _uc_fxaa_replace([=[    copy_prog = link(FULLSCREEN_VS, COPY_FS);]=] [=[    if(uc_pc_settings.fxaa || uc_pc_settings.brightness!=100) {
        uc_fxaa_program=link(FULLSCREEN_VS,uc_fxaa::fragment);
        if(uc_fxaa_program) {
            uc_fxaa_rect=glGetUniformLocation(uc_fxaa_program,"output_rect");
            if(uc_fxaa_rect>=0) {
                glCreateSamplers(1,&uc_fxaa_sampler);
                if(uc_fxaa_sampler) {
                    glSamplerParameteri(uc_fxaa_sampler,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
                    glSamplerParameteri(uc_fxaa_sampler,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
                    glSamplerParameteri(uc_fxaa_sampler,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);
                    glSamplerParameteri(uc_fxaa_sampler,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
                }
            }
        }
    }
    rt_log("UC_FXAA requested=%d effective=%d",int(uc_pc_settings.fxaa),
        int(uc_pc_settings.fxaa && uc_fxaa_program && uc_fxaa_sampler && uc_fxaa_rect>=0));
    rt_log("UC_BRIGHTNESS percent=%d",uc_pc_settings.brightness);
    copy_prog = link(FULLSCREEN_VS, COPY_FS);]=])
    _uc_fxaa_replace([=[        glNamedFramebufferTexture(copy_fbo, GL_COLOR_ATTACHMENT0, t.name, 0);
        glBlitNamedFramebuffer(copy_fbo, 0, 0, 0, t.w, t.h, dx, dy + dh, dx + dw, dy,   // top row first
                               GL_COLOR_BUFFER_BIT, GL_LINEAR);]=] [=[        if(uc_fxaa_program && uc_fxaa_sampler && uc_fxaa_rect>=0 && t.name && t.w>0 && t.h>0 && dw>0 && dh>0) {
            glViewport(dx,dy,dw,dh);
            glDisable(GL_BLEND);
            glDisable(GL_COLOR_LOGIC_OP);
            glDisable(GL_DEPTH_TEST);
            glDisable(GL_CULL_FACE);
            glUseProgram(uc_fxaa_program);
            glProgramUniform4i(uc_fxaa_program,uc_fxaa_rect,dx,dy,dw,dh);
            glProgramUniform1i(uc_fxaa_program,15,uc_pc_settings.brightness);
            glProgramUniform1i(uc_fxaa_program,16,int(!uc_pc_settings.fxaa));
            glBindTextureUnit(0,t.name);
            glBindSampler(0,uc_fxaa_sampler);
            glBindVertexArray(empty_vao);
            glDrawArrays(GL_TRIANGLES,0,3);
            glBindVertexArray(vao);
            glBindSampler(0,0);
            static bool logged=false;
            if(!logged) {
                logged=true;
                if(uc_pc_settings.fxaa) rt_log("UC_FXAA applied source=%dx%d output=%dx%d",t.w,t.h,dw,dh);
                else rt_log("UC_BRIGHTNESS applied percent=%d",uc_pc_settings.brightness);
            }
        } else {
            glNamedFramebufferTexture(copy_fbo, GL_COLOR_ATTACHMENT0, t.name, 0);
            glBlitNamedFramebuffer(copy_fbo, 0, 0, 0, t.w, t.h, dx, dy + dh, dx + dw, dy,   // top row first
                                   GL_COLOR_BUFFER_BIT, GL_LINEAR);
        }]=])
endif()
