// Included in the renderer's anonymous namespace, immediately after efb_gather.h.
// The existing compute dispatch captures ALL native samples into its SSBO.
// Only the CPU transfer is restricted. No live-EFB resampling on cache misses.
static const bool uc_rect_requested=[] { const char* s=std::getenv("UC_EFB_RECT"); return s && std::strcmp(s,"1")==0; }();
static const bool uc_compact_requested=[] { const char* s=std::getenv("UC_EFB_COMPACT"); return s && std::strcmp(s,"1")==0; }();
static const bool uc_compact_verify=[] { const char* s=std::getenv("UC_EFB_COMPACT_VERIFY"); return s && std::strcmp(s,"1")==0; }();
static bool uc_compact_disabled=false;
static uint64_t uc_compact_epoch=0, uc_compact_retained=0;
static uint64_t uc_compact_captures=0, uc_compact_expansions=0, uc_compact_bytes=0, uc_compact_matches=0;
static std::vector<uint32_t> uc_compact_words, uc_compact_color, uc_compact_depth;
static std::vector<uint32_t> uc_compact_ref_color, uc_compact_ref_depth;

static void uc_compact_report() {
    rt_log("UC_EFB_COMPACT captures=%llu expansions=%llu bytes=%llu verified=%llu verify=%d",
        (unsigned long long)uc_compact_captures,(unsigned long long)uc_compact_expansions,
        (unsigned long long)uc_compact_bytes,(unsigned long long)uc_compact_matches,int(uc_compact_verify));
}
static void uc_compact_new_generation() {
    uc_compact_retained=0;
    if(++uc_compact_epoch==0) ++uc_compact_epoch;
    uc_compact_ref_color.clear(); uc_compact_ref_depth.clear();
}
static void uc_compact_publish(uc_efb::Slice& out,uc_efb::Slice value,
                               std::vector<uint32_t>& color,std::vector<uint32_t>& depth) {
    std::lock_guard<std::mutex> lk(rb_mx);
    rb_argb->swap(color); rb_z->swap(depth); out=value;
    rb_ready=true; rb_cv.notify_all();
}
// Deliberately independent original scaled glReadPixels reference, only in verification mode.
static bool uc_compact_reference() {
    const int w=EFB_W*S,h=EFB_H*S;
    std::vector<uint8_t> px(size_t(w)*h*4);
    std::vector<float> dz(size_t(w)*h);
    glBindFramebuffer(GL_READ_FRAMEBUFFER,efb_fbo); glPixelStorei(GL_PACK_ALIGNMENT,1);
    glReadPixels(0,0,w,h,GL_RGBA,GL_UNSIGNED_BYTE,px.data());
    glReadPixels(0,0,w,h,GL_DEPTH_COMPONENT,GL_FLOAT,dz.data());
    if(glGetError()!=GL_NO_ERROR) return false;
    uc_compact_ref_color.resize(EFB_W*EFB_H); uc_compact_ref_depth.resize(EFB_W*EFB_H);
    for(int y=0;y<EFB_H;++y) for(int x=0;x<EFB_W;++x) {
        const size_t i=size_t(y)*S*w+size_t(x)*S,j=size_t(y)*EFB_W+x;
        const auto* c=&px[i*4];
        uc_compact_ref_color[j]=uint32_t(c[3])<<24|uint32_t(c[0])<<16|uint32_t(c[1])<<8|c[2];
        uc_compact_ref_depth[j]=uc_efb::depth_word(dz[i]);
    }
    return true;
}
static void uc_compact_decode() {
    const auto start=uc_sync_active()?Clock::now():Clock::time_point{};
    uc_efb::decode(uc_compact_words,uc_compact_color,uc_compact_depth);
    if(uc_sync_active()) uc_efb_convert.add(uc_sync::elapsed(start));
}
static bool uc_compact_capture(uc_efb::Slice* out,uint32_t hint) {
    if(!out || !uc_compact_requested || uc_compact_disabled || !uc_efb_enabled || uc_efb_verify || S<=1 || !uc_efb::depth_hint(hint)) return false;
    if(!uc_efb_init()) { uc_compact_disabled=true; rt_log("UC_EFB_COMPACT init failed; using full readback"); return false; }
    const auto slice=uc_rect_requested
        ?uc_efb::around_xy((hint>>2)&0x3ffu,(hint>>12)&0x3ffu,uc_compact_epoch)
        :uc_efb::around((hint>>12)&0x3ffu,uc_compact_epoch);
    uc_compact_words.resize(slice.bytes()/4);
    GLint prev=0; uc_get_integer(GL_CURRENT_PROGRAM,&prev);
    glUseProgram(uc_efb_program); glProgramUniform1i(uc_efb_program,0,S);
    glProgramUniform1i(uc_efb_program,1,int(slice.left|(slice.first<<16)));
    glProgramUniform1i(uc_efb_program,2,slice.packed()?int(slice.columns|(slice.rows<<16)):0);
    glBindTextureUnit(8,efb_col); glBindTextureUnit(9,efb_dep);
    glBindSampler(8,0); glBindSampler(9,0);
    glBindBufferBase(GL_SHADER_STORAGE_BUFFER,0,uc_efb_buffer);
    const auto start=uc_sync_active()?Clock::now():Clock::time_point{};
    uc_dispatch_compute((EFB_W+15)/16,(EFB_H+15)/16,1);
    uc_memory_barrier(GL_BUFFER_UPDATE_BARRIER_BIT);
    uc_get_buffer(uc_efb_buffer,slice.offset(),slice.bytes(),uc_compact_words.data());
    if(uc_sync_active()) uc_efb_gpu.add(uc_sync::elapsed(start));
    glBindBufferBase(GL_SHADER_STORAGE_BUFFER,0,0);
    glBindTextureUnit(8,0); glBindTextureUnit(9,0); glUseProgram(GLuint(prev));
    glBindFramebuffer(GL_READ_FRAMEBUFFER,efb_fbo); glPixelStorei(GL_PACK_ALIGNMENT,1);
    if(glGetError()!=GL_NO_ERROR) { uc_compact_disabled=true; rt_log("UC_EFB_COMPACT capture GL error; using full readback"); return false; }
    uc_compact_decode();
    if(uc_compact_verify) {
        if(!uc_compact_reference()) { uc_compact_disabled=true; rt_log("UC_EFB_COMPACT reference GL error; using full readback"); return false; }
        if(!uc_efb::matches(slice,uc_compact_color,uc_compact_ref_color) || !uc_efb::matches(slice,uc_compact_depth,uc_compact_ref_depth)) {
            uc_compact_disabled=true; uc_efb_enabled=false;
            rt_log("UC_EFB_COMPACT_VERIFY mismatch; using reference");
            uc_compact_publish(*out,{},uc_compact_ref_color,uc_compact_ref_depth); return true;
        }
        ++uc_compact_matches;
    }
    uc_compact_retained=slice.generation;
    if(!uc_compact_captures && uc_rect_requested)
        rt_log("UC_EFB_RECT enabled=1 initial_bytes=%u max_bytes=%u",unsigned(slice.bytes()),unsigned(uc_efb::packed_bytes));
    ++uc_compact_captures; uc_compact_bytes+=slice.bytes();
    if(uc_compact_captures==1 || ((uc_sync_active() || uc_compact_verify) && uc_compact_captures%120==0)) uc_compact_report();
    uc_compact_publish(*out,slice,uc_compact_color,uc_compact_depth); return true;
}
static void uc_compact_expand(uc_efb::Slice* out) {
    // Never use the current live EFB for an old generation.
    if(!out || !out->compact() || out->generation!=uc_compact_retained)
        rt_die("UC_EFB_COMPACT lost snapshot generation");
    const uc_efb::Slice full;
    uc_compact_words.resize(full.bytes()/4);
    const auto start=uc_sync_active()?Clock::now():Clock::time_point{};
    uc_get_buffer(uc_efb_buffer,0,full.bytes(),uc_compact_words.data());
    if(uc_sync_active()) uc_efb_gpu.add(uc_sync::elapsed(start));
    const bool ok=glGetError()==GL_NO_ERROR;
    if(ok) uc_compact_decode();
    const bool mismatch=uc_compact_verify && (!ok || uc_compact_color!=uc_compact_ref_color || uc_compact_depth!=uc_compact_ref_depth);
    if(!ok || mismatch) {
        if(!uc_compact_verify || uc_compact_ref_color.size()!=size_t(EFB_W)*EFB_H || uc_compact_ref_depth.size()!=size_t(EFB_W)*EFB_H)
            rt_die("UC_EFB_COMPACT retained snapshot read failed");
        uc_compact_disabled=true; uc_efb_enabled=false;
        rt_log("UC_EFB_COMPACT_VERIFY expansion mismatch; using retained reference");
        uc_compact_color.swap(uc_compact_ref_color); uc_compact_depth.swap(uc_compact_ref_depth);
    }
    ++uc_compact_expansions; uc_compact_bytes+=full.bytes(); uc_compact_retained=0;
    if(uc_compact_expansions==1 || ((uc_sync_active() || uc_compact_verify) && (uc_compact_expansions<=4 || uc_compact_expansions%120==0))) uc_compact_report();
    uc_compact_publish(*out,{},uc_compact_color,uc_compact_depth);
}
