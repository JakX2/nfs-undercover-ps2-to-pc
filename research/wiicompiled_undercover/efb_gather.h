// Included inside video.cpp's anonymous namespace, after the GL helpers.
// Units 8 and 9 and SSBO binding 0 are unused by the pinned GX renderer.
static const char* uc_efb_cs = R"GLSL(#version 450 core
layout(local_size_x=16, local_size_y=16) in;
layout(binding=8) uniform sampler2D col;
layout(binding=9) uniform sampler2D dep;
layout(location=0) uniform int scale;
layout(location=1) uniform int packed_origin;
layout(location=2) uniform int packed_extent;
layout(std430,binding=0) writeonly buffer Output { uvec2 pixels[]; };
void main() {
    ivec2 p=ivec2(gl_GlobalInvocationID.xy);
    if(p.x>=640 || p.y>=528) return;
    ivec2 s=p*scale;
    uvec4 c=uvec4(round(texelFetch(col,s,0)*255.0));
    uvec2 value=uvec2((c.a<<24)|(c.r<<16)|(c.g<<8)|c.b,
                      floatBitsToUint(texelFetch(dep,s,0).r));
    pixels[p.y*640+p.x]=value;
    // Keep the entire same-generation snapshot. Also pack the hinted
    // rectangle into a non-overlapping tail for a single small transfer.
    if(packed_extent!=0) {
        ivec2 origin=ivec2(packed_origin&65535,packed_origin>>16);
        ivec2 extent=ivec2(packed_extent&65535,packed_extent>>16);
        ivec2 q=p-origin;
        if(all(greaterThanEqual(q,ivec2(0))) && all(lessThan(q,extent)))
            pixels[640*528+q.y*extent.x+q.x]=value;
    }
}
)GLSL";
static bool uc_efb_enabled = [] { const char* s=std::getenv("UC_EFB_GATHER"); return s && std::strcmp(s,"1")==0; }();
static const bool uc_efb_verify = [] { const char* s=std::getenv("UC_EFB_VERIFY"); return s && std::strcmp(s,"1")==0; }();
static GLuint uc_efb_program=0, uc_efb_buffer=0;
static PFNGLDISPATCHCOMPUTEPROC uc_dispatch_compute=nullptr;
static PFNGLMEMORYBARRIERPROC uc_memory_barrier=nullptr;
static PFNGLGETNAMEDBUFFERSUBDATAPROC uc_get_buffer=nullptr;
static PFNGLGETINTEGERVPROC uc_get_integer=nullptr;
static uint64_t uc_efb_checks=0;
static bool uc_efb_init() {
    if(uc_efb_program) return true;
    uc_dispatch_compute=reinterpret_cast<PFNGLDISPATCHCOMPUTEPROC>(SDL_GL_GetProcAddress("glDispatchCompute"));
    uc_memory_barrier=reinterpret_cast<PFNGLMEMORYBARRIERPROC>(SDL_GL_GetProcAddress("glMemoryBarrier"));
    uc_get_buffer=reinterpret_cast<PFNGLGETNAMEDBUFFERSUBDATAPROC>(SDL_GL_GetProcAddress("glGetNamedBufferSubData"));
    uc_get_integer=reinterpret_cast<PFNGLGETINTEGERVPROC>(SDL_GL_GetProcAddress("glGetIntegerv"));
    if(!uc_dispatch_compute || !uc_memory_barrier || !uc_get_buffer || !uc_get_integer) return false;
    GLuint sh=glCreateShader(GL_COMPUTE_SHADER);
    glShaderSource(sh,1,&uc_efb_cs,nullptr); glCompileShader(sh);
    GLint ok=0; glGetShaderiv(sh,GL_COMPILE_STATUS,&ok);
    if(!ok) { glDeleteShader(sh); return false; }
    GLuint p=glCreateProgram(); glAttachShader(p,sh); glLinkProgram(p); glDeleteShader(sh);
    glGetProgramiv(p,GL_LINK_STATUS,&ok);
    if(!ok) { glDeleteProgram(p); return false; }
    glCreateBuffers(1,&uc_efb_buffer);
    glNamedBufferStorage(uc_efb_buffer,EFB_W*EFB_H*8+15*15*8,nullptr,0);
    uc_efb_program=p;
    rt_log("UC_EFB_GATHER enabled=1 verify=%d", int(uc_efb_verify));
    return true;
}
static bool uc_efb_gather(std::vector<uint32_t>& colors,std::vector<uint32_t>& depth) {
    if(!uc_efb_enabled || S<=1) return false;
    if(!uc_efb_init()) { uc_efb_enabled=false; rt_log("UC_EFB_GATHER unavailable; using reference"); return false; }
    static std::vector<uint32_t> words(EFB_W*EFB_H*2);
    GLint prev=0; uc_get_integer(GL_CURRENT_PROGRAM,&prev);
    glUseProgram(uc_efb_program); glProgramUniform1i(uc_efb_program,0,S);
    glProgramUniform1i(uc_efb_program,2,0); // full snapshot, no packed tail
    glBindTextureUnit(8,efb_col); glBindTextureUnit(9,efb_dep);
    glBindSampler(8,0); glBindSampler(9,0);
    glBindBufferBase(GL_SHADER_STORAGE_BUFFER,0,uc_efb_buffer);
    const auto uc_gpu_start=uc_sync_active()?Clock::now():Clock::time_point{};
    uc_dispatch_compute((EFB_W+15)/16,(EFB_H+15)/16,1);
    uc_memory_barrier(GL_BUFFER_UPDATE_BARRIER_BIT);
    uc_get_buffer(uc_efb_buffer,0,words.size()*sizeof(uint32_t),words.data());
    if(uc_sync_active()) uc_efb_gpu.add(uc_sync::elapsed(uc_gpu_start));
    glBindBufferBase(GL_SHADER_STORAGE_BUFFER,0,0);
    glBindTextureUnit(8,0); glBindTextureUnit(9,0); glUseProgram(GLuint(prev));
    // Preserve the reference framebuffer binding and pixel packing state.
    glBindFramebuffer(GL_READ_FRAMEBUFFER,efb_fbo); glPixelStorei(GL_PACK_ALIGNMENT,1);
    if(glGetError()!=GL_NO_ERROR) { uc_efb_enabled=false; rt_log("UC_EFB_GATHER GL error; using reference"); return false; }
    const auto uc_convert_start=uc_sync_active()?Clock::now():Clock::time_point{};
    colors.resize(EFB_W*EFB_H); depth.resize(EFB_W*EFB_H);
    for(size_t i=0;i<colors.size();++i) {
        colors[i]=words[2*i];
        float z; std::memcpy(&z,&words[2*i+1],4);
        depth[i]=uint32_t(std::clamp(z,0.0f,1.0f)*16777215.0f);
    }
    if(uc_sync_active()) uc_efb_convert.add(uc_sync::elapsed(uc_convert_start));
    return true;
}
