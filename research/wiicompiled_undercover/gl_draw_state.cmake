# Cache only the draw path. All external state mutations conservatively
# invalidate the relevant cache; preserve existing order and uniform updates.
option(UC_GL_STATE_CACHE "Build opt-in draw-state memoization" OFF)
if(UC_GL_STATE_CACHE)
    function(_uc_gl_replace old new)
        string(FIND "${_uc_video}" "${old}" pos)
        if(pos LESS 0)
            message(FATAL_ERROR "GL state cache patch anchor missing: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" result "${_uc_video}")
        set(_uc_video "${result}" PARENT_SCOPE)
    endfunction()
    _uc_gl_replace([=[#include "renderer_shader_key.h"]=] [=[#include "renderer_shader_key.h"
#include "gl_draw_state.h"]=])
    _uc_gl_replace([=[// ---- GL helpers ---------------------------------------------------------------------------------]=] [=[static UcDrawState uc_draw_state;
static const bool uc_gl_cache_on = [] {
    const char* s = std::getenv("UC_GL_STATE_CACHE");
    return s && std::strcmp(s,"1")==0 && !std::getenv("WIIKIT_GLDEBUG");
}();
static const bool uc_gl_profile = [] {
    const char* s = std::getenv("UC_GL_STATE_PROFILE");
    return s && std::strcmp(s,"1")==0;
}();
static void uc_gl_report() {
    if (!uc_gl_profile) return;
    auto report = [](const char* name, uint64_t checks, uint64_t skips) {
        rt_log("UC_GL_STATE group=%s checks=%llu skips=%llu", name,
               (unsigned long long)checks, (unsigned long long)skips);
    };
    auto slot = [&](const char* name, const auto& s) { report(name,s.checks,s.skips); };
    slot("framebuffer",uc_draw_state.framebuffer); slot("program",uc_draw_state.program);
    slot("viewport",uc_draw_state.viewport); slot("scissor",uc_draw_state.scissor);
    slot("depth",uc_draw_state.depth); slot("color",uc_draw_state.color); slot("cull",uc_draw_state.cull);
    uint64_t tc=0, ts=0, sc=0, ss=0;
    for (int i=0;i<8;++i) {
        tc+=uc_draw_state.texture[i].checks; ts+=uc_draw_state.texture[i].skips;
        sc+=uc_draw_state.sampler[i].checks; ss+=uc_draw_state.sampler[i].skips;
    }
    report("texture",tc,ts); report("sampler",sc,ss);
}
// ---- GL helpers ---------------------------------------------------------------------------------]=])
    _uc_gl_replace([=[    if (t.name) glDeleteTextures(1, &t.name);]=] [=[    if (t.name) {
        if (uc_gl_cache_on) uc_draw_state.invalidate_textures();
        glDeleteTextures(1, &t.name);
    }]=])
    _uc_gl_replace([=[void efb_clear(int x, int y, int w, int h) {]=] [=[void efb_clear(int x, int y, int w, int h) {
    if (uc_gl_cache_on) uc_draw_state.invalidate();]=])
    _uc_gl_replace([=[void efb_copy(uint32_t v) {]=] [=[void efb_copy(uint32_t v) {
    if (uc_gl_cache_on) uc_draw_state.invalidate();]=])
    _uc_gl_replace([=[void present() {]=] [=[void present() {
    if (uc_gl_cache_on) uc_draw_state.invalidate();]=])
    _uc_gl_replace([=[void setup() {]=] [=[void setup() {
    uc_draw_state.invalidate();
    if (uc_gl_cache_on) rt_log("UC_GL_STATE_CACHE enabled=1");]=])
    _uc_gl_replace([=[            if (c.readback) {
                auto tr = Clock::now();]=] [=[            if (c.readback) {
                if (uc_gl_cache_on) uc_draw_state.invalidate();
                auto tr = Clock::now();]=])
    _uc_gl_replace([=[            gx_report();]=] [=[            uc_gl_report();
            gx_report();]=])
    _uc_gl_replace([=[        glBindTextureUnit(m, name);]=] [=[        if (uc_draw_state.texture[m].needs({name},uc_gl_cache_on,uc_gl_profile)) glBindTextureUnit(m, name);]=])
    _uc_gl_replace([=[        glBindSampler(m, samplers[m]);]=] [=[        if (uc_draw_state.sampler[m].needs({samplers[m]},uc_gl_cache_on,uc_gl_profile)) glBindSampler(m, samplers[m]);]=])
    _uc_gl_replace([=[    ++cnt.draws;
    glBindFramebuffer(GL_FRAMEBUFFER, efb_fbo);
    glUseProgram(prog);]=] [=[    ++cnt.draws;
    if (uc_draw_state.framebuffer.needs({efb_fbo},uc_gl_cache_on,uc_gl_profile)) glBindFramebuffer(GL_FRAMEBUFFER, efb_fbo);
    if (uc_draw_state.program.needs({prog},uc_gl_cache_on,uc_gl_profile)) glUseProgram(prog);]=])
    _uc_gl_replace([=[    glViewportIndexedf(0, (fx(0x101D)]=] [=[    if (uc_draw_state.viewport.needs({uint32_t(S),bp[0x59],xf[0x101A],xf[0x101B],xf[0x101D],xf[0x101E]},uc_gl_cache_on,uc_gl_profile))
        glViewportIndexedf(0, (fx(0x101D)]=])
    _uc_gl_replace([=[    glEnable(GL_SCISSOR_TEST);
    glScissor(sx0 * S, sy0 * S, (sx1 - sx0) * S, (sy1 - sy0) * S);]=] [=[    if (uc_draw_state.scissor.needs({uint32_t(S),bp[0x59],bp[0x20],bp[0x21]},uc_gl_cache_on,uc_gl_profile)) {
        glEnable(GL_SCISSOR_TEST);
        glScissor(sx0 * S, sy0 * S, (sx1 - sx0) * S, (sy1 - sy0) * S);
    }]=])
    _uc_gl_replace([=[    if (zm & 1) { glEnable(GL_DEPTH_TEST); glDepthFunc(zf[zm >> 1 & 7]); }
    else glDisable(GL_DEPTH_TEST);
    glDepthMask(zm >> 4 & 1);]=] [=[    if (uc_draw_state.depth.needs({zm & 31},uc_gl_cache_on,uc_gl_profile)) {
        if (zm & 1) { glEnable(GL_DEPTH_TEST); glDepthFunc(zf[zm >> 1 & 7]); }
        else glDisable(GL_DEPTH_TEST);
        glDepthMask(zm >> 4 & 1);
    }]=])
    _uc_gl_replace([=[    glColorMask(cm >> 3 & 1, cm >> 3 & 1, cm >> 3 & 1, (cm >> 4 & 1) && has_alpha);]=] [=[    if (uc_draw_state.color.needs({cm,uint32_t(has_alpha)},uc_gl_cache_on,uc_gl_profile)) {
    glColorMask(cm >> 3 & 1, cm >> 3 & 1, cm >> 3 & 1, (cm >> 4 & 1) && has_alpha);]=])
    _uc_gl_replace([=[    // GX's front faces are clockwise on screen: counter-clockwise for GL,]=] [=[    }
    // GX's front faces are clockwise on screen: counter-clockwise for GL,]=])
    _uc_gl_replace([=[    if (tri && cull) { glEnable(GL_CULL_FACE); glCullFace(cull == 1 ? GL_BACK : GL_FRONT); }
    else glDisable(GL_CULL_FACE);]=] [=[    if (uc_draw_state.cull.needs({uint32_t(tri),cull},uc_gl_cache_on,uc_gl_profile)) {
        if (tri && cull) { glEnable(GL_CULL_FACE); glCullFace(cull == 1 ? GL_BACK : GL_FRONT); }
        else glDisable(GL_CULL_FACE);
    }]=])
    message(STATUS "UC_GL_STATE_CACHE built; runtime opt-in, disabled in GL debug mode")
endif()
