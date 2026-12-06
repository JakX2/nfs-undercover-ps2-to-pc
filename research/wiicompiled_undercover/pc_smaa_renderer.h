// Included in the renderer's anonymous namespace immediately before present().
// All resources are host-only. A failed initialization or draw reverts to blit.
static const bool uc_smaa_reuse_enabled=[] {
    const char* s=std::getenv("UC_SMAA_REUSE");
    return s && std::strcmp(s,"1")==0;
}();
static uc_smaa::Reuse uc_smaa_cache;
static GLuint uc_smaa_program[3]{},uc_smaa_sampler=0,uc_smaa_area=0,uc_smaa_search=0,uc_smaa_fbo=0;
static GLint uc_smaa_rect[3]{-1,-1,-1};
static GLuint uc_smaa_targets[3]{}; // resampled color, edges, blending weights
static int uc_smaa_w=0,uc_smaa_h=0;
static bool uc_smaa_ready=false,uc_smaa_failed=false;
static void uc_smaa_release_targets() {
    uc_smaa_cache.invalidate();
    if(uc_smaa_fbo) glNamedFramebufferTexture(uc_smaa_fbo,GL_COLOR_ATTACHMENT0,0,0);
    glDeleteTextures(3,uc_smaa_targets);
    for(auto& t:uc_smaa_targets) t=0;
    uc_smaa_w=uc_smaa_h=0;
}
static bool uc_smaa_init() {
    if(!uc_pc_settings.smaa || uc_smaa_failed) return false;
    for(int i=0;i<3;++i) {
        uc_smaa_program[i]=link(FULLSCREEN_VS,uc_smaa::fragment(uc_smaa_reference,i));
        if(!uc_smaa_program[i]) return false;
        uc_smaa_rect[i]=glGetUniformLocation(uc_smaa_program[i],"uc_rect");
        if(uc_smaa_rect[i]<0) return false;
    }
    glCreateSamplers(1,&uc_smaa_sampler);
    if(!uc_smaa_sampler) return false;
    glSamplerParameteri(uc_smaa_sampler,GL_TEXTURE_MIN_FILTER,GL_LINEAR);
    glSamplerParameteri(uc_smaa_sampler,GL_TEXTURE_MAG_FILTER,GL_LINEAR);
    glSamplerParameteri(uc_smaa_sampler,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);
    glSamplerParameteri(uc_smaa_sampler,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
    glCreateTextures(GL_TEXTURE_2D,1,&uc_smaa_area);
    glCreateTextures(GL_TEXTURE_2D,1,&uc_smaa_search);
    glCreateFramebuffers(1,&uc_smaa_fbo);
    if(!uc_smaa_area || !uc_smaa_search || !uc_smaa_fbo) return false;
    static_assert(sizeof(areaTexBytes)==160*560*2 && sizeof(searchTexBytes)==64*16);
    glPixelStorei(GL_UNPACK_ALIGNMENT,1);
    glTextureStorage2D(uc_smaa_area,1,GL_RG8,160,560);
    glTextureSubImage2D(uc_smaa_area,0,0,0,160,560,GL_RG,GL_UNSIGNED_BYTE,areaTexBytes);
    glTextureStorage2D(uc_smaa_search,1,GL_R8,64,16);
    glTextureSubImage2D(uc_smaa_search,0,0,0,64,16,GL_RED,GL_UNSIGNED_BYTE,searchTexBytes);
    return glGetError()==GL_NO_ERROR;
}
static bool uc_smaa_resize(int w,int h) {
    if(w==uc_smaa_w && h==uc_smaa_h) return true;
    uc_smaa_release_targets();
    glCreateTextures(GL_TEXTURE_2D,3,uc_smaa_targets);
    for(auto t:uc_smaa_targets) {
        if(!t) return false;
        glTextureStorage2D(t,1,GL_RGBA8,w,h);
        glNamedFramebufferTexture(uc_smaa_fbo,GL_COLOR_ATTACHMENT0,t,0);
        if(glCheckNamedFramebufferStatus(uc_smaa_fbo,GL_FRAMEBUFFER)!=GL_FRAMEBUFFER_COMPLETE) return false;
    }
    if(glGetError()!=GL_NO_ERROR) return false;
    uc_smaa_w=w;uc_smaa_h=h;
    return true;
}
static void uc_smaa_draw(int pass,int x,int y,int w,int h,GLuint input,GLuint aux,GLuint search) {
    glViewport(x,y,w,h);
    glUseProgram(uc_smaa_program[pass]);
    glProgramUniform4i(uc_smaa_program[pass],uc_smaa_rect[pass],x,y,w,h);
    if(pass==2) glProgramUniform1i(uc_smaa_program[pass],15,uc_pc_settings.brightness);
    glBindTextureUnit(0,input);glBindTextureUnit(1,aux);glBindTextureUnit(2,search);
    glDrawArrays(GL_TRIANGLES,0,3);
}
static bool uc_smaa_present(GLuint source,uint64_t generation,int sw,int sh,int x,int y,int w,int h) {
    if(!uc_smaa_ready || uc_smaa_failed || !source || sw<=0 || sh<=0 || w<=0 || h<=0) return false;
    if(!uc_smaa_resize(w,h)) {
        uc_smaa_release_targets();uc_smaa_failed=true;
        rt_log("UC_SMAA target allocation failed; using original blit");return false;
    }
    glDisable(GL_BLEND);glDisable(GL_COLOR_LOGIC_OP);glDisable(GL_DEPTH_TEST);glDisable(GL_CULL_FACE);
    glDisable(GL_SCISSOR_TEST);glDisable(GL_STENCIL_TEST);glDisable(GL_FRAMEBUFFER_SRGB);
    glColorMask(1,1,1,1);
    const uc_smaa::FrameKey key{generation,source,sw,sh,w,h};
    const bool reuse=uc_smaa_cache.hit(uc_smaa_reuse_enabled,key);
    if(!reuse) {
        uc_smaa_cache.invalidate();
        // Resolve to the actual output-pixel grid before edge detection.
        glNamedFramebufferTexture(copy_fbo,GL_COLOR_ATTACHMENT0,source,0);
        glNamedFramebufferTexture(uc_smaa_fbo,GL_COLOR_ATTACHMENT0,uc_smaa_targets[0],0);
        glBlitNamedFramebuffer(copy_fbo,uc_smaa_fbo,0,0,sw,sh,0,0,w,h,GL_COLOR_BUFFER_BIT,GL_LINEAR);
    }
    glBindVertexArray(empty_vao);
    for(unsigned u=0;u<3;++u) glBindSampler(u,uc_smaa_sampler);
    if(!reuse) {
        glBindFramebuffer(GL_FRAMEBUFFER,uc_smaa_fbo);
        glClearColor(0,0,0,0);
        glNamedFramebufferTexture(uc_smaa_fbo,GL_COLOR_ATTACHMENT0,uc_smaa_targets[1],0);
        glClear(GL_COLOR_BUFFER_BIT);
        uc_smaa_draw(0,0,0,w,h,uc_smaa_targets[0],0,0);
        glNamedFramebufferTexture(uc_smaa_fbo,GL_COLOR_ATTACHMENT0,uc_smaa_targets[2],0);
        glClear(GL_COLOR_BUFFER_BIT);
        uc_smaa_draw(1,0,0,w,h,uc_smaa_targets[1],uc_smaa_area,uc_smaa_search);
    }
    // Always redraw the current window buffer; never rely on swap preservation.
    glBindFramebuffer(GL_FRAMEBUFFER,0);
    uc_smaa_draw(2,x,y,w,h,uc_smaa_targets[0],uc_smaa_targets[2],0);
    glBindVertexArray(vao);
    for(unsigned u=0;u<3;++u) {glBindSampler(u,0);glBindTextureUnit(u,0);}
    glClearColor(0,0,0,1);
    if(glGetError()!=GL_NO_ERROR) {
        uc_smaa_cache.invalidate();
        uc_smaa_failed=true;rt_log("UC_SMAA draw error; using original blit");return false;
    }
    uc_smaa_cache.record(uc_smaa_reuse_enabled,key,reuse);
    static bool logged=false;
    if(!logged) {logged=true;rt_log("UC_SMAA applied source=%dx%d output=%dx%d preset=high",sw,sh,w,h);}
    return true;
}
