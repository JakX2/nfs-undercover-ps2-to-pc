# Included after the owner-local panel upload patch. Changes only a tagged
# texture's compatible draw, with the original viewport restored before return.
function(_uc_panel_zoom_replace old new)
    string(FIND "${_uc_video}" "${old}" first)
    string(FIND "${_uc_video}" "${old}" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "Pad panel zoom anchor mismatch: ${old}")
    endif()
    string(REPLACE "${old}" "${new}" result "${_uc_video}")
    set(_uc_video "${result}" PARENT_SCOPE)
endfunction()

# Presentation owns the base Tex rewrite. Keep its generation suffix
# intact for the later VI-ready patch.
_uc_panel_zoom_replace([=[struct Tex { GLuint name = 0; int w = 0, h = 0, levels = 0; uint64_t uc_generation=0; };]=]
                       [=[struct Tex { GLuint name = 0; int w = 0, h = 0, levels = 0; bool uc_panel = false; uint64_t uc_generation=0; };]=])
_uc_panel_zoom_replace([=[    if (!uc_pad_panel_enabled()) return false;
    static const auto panel=uc_load_control_art("UC_PC_PAD_PANEL_PATH",uc_panel_bytes);]=]
                       [=[    t.uc_panel=false;
    if (!uc_pad_panel_enabled()) return false;
    static const auto panel=uc_load_control_art("UC_PC_PAD_PANEL_PATH",uc_panel_bytes);]=])
_uc_panel_zoom_replace([=[    active_id=id;active=true;]=]
                       [=[    t.uc_panel=true;
    active_id=id;active=true;]=])

_uc_panel_zoom_replace([=[void draw(uint8_t prim, uint8_t vflags, const uint8_t* pieces, uint32_t npieces) {]=] [=[
bool uc_panel_draw_zoom(uint8_t prim,const uint8_t* vtx,uint32_t n,uint32_t npieces,
                        UcPanelViewport base,UcPanelViewport& zoom) {
    static const float scale=uc_panel_zoom_factor(std::getenv("UC_PC_PAD_PANEL_SCALE"));
    if (scale<=1 || !uc_pad_panel_uploaded.load(std::memory_order_acquire)) return false;
    const uint32_t used=used_maps();
    bool matched=false;
    for (unsigned m=0;m<8;++m) {
        if (!(used&(1u<<m)) || (map_src[m]>>32)) continue;
        auto it=texs.find(uint32_t(map_src[m]));
        if (it!=texs.end() && it->second.uc_panel) {matched=true;break;}
    }
    if (!matched) return false;
    static unsigned skipped=0,applied=0;
    auto reject=[&](const char* why) {
        if (skipped<8) {
            ++skipped;
            rt_log("UC_PAD_PANEL_ZOOM skipped %s prim=%02X vertices=%u pieces=%u maps=%02X projection=%u",why,unsigned(prim),n,npieces,used,xf[0x1026]);
        }
        return false;
    };
    if ((used&(used-1)) || npieces!=1 || xf[0x1026]!=1 ||
        !(((prim==0x80 || prim==0x88 || prim==0x98 || prim==0xA0) && n==4) || (prim==0x90 && n==6)))
        return reject("draw shape");
    UcPanelPoint points[6]{};
    // Match the pinned vertex shader's orthographic projection and
    // signed viewport, without modifying original vertex attributes.
    for (uint32_t i=0;i<n;++i) {
        GVtx v;
        std::memcpy(&v,vtx+size_t(i)*sizeof(GVtx),sizeof v);
        const uint32_t pm=uint32_t(v.mtx[0])*4u;
        if (pm>0x3f4u) return reject("matrix range");
        float eye[2]{};
        for (unsigned r=0;r<2;++r) {
            const uint32_t p=pm+4*r;
            eye[r]=fx(p)*v.pos[0]+fx(p+1)*v.pos[1]+fx(p+2)*v.pos[2]+fx(p+3);
        }
        points[i].x=(fx(0x1020)*eye[0]+fx(0x1021))*(fx(0x101A)<0?-1.0f:1.0f);
        points[i].y=(fx(0x1022)*eye[1]+fx(0x1023))*(fx(0x101B)<0?-1.0f:1.0f);
    }
    if (!uc_panel_zoom_rect(base,points,n,scale,zoom)) return reject("projection bounds");
    if (applied<8) {
        ++applied;
        rt_log("UC_PAD_PANEL_ZOOM applied scale=%.2f viewport=%.1f,%.1f,%.1f,%.1f",scale,zoom.x,zoom.y,zoom.w,zoom.h);
    }
    return true;
}
void draw(uint8_t prim, uint8_t vflags, const uint8_t* pieces, uint32_t npieces) {]=])
_uc_panel_zoom_replace([=[    vbo_off += bytes;
    GLenum mode;]=] [=[    vbo_off += bytes;
    const UcPanelViewport uc_original_viewport{
        (fx(0x101D)-wd-float(offx))*float(S),(fx(0x101E)-ht-float(offy))*float(S),
        2*wd*float(S),2*ht*float(S)};
    UcPanelViewport uc_zoom_viewport;
    const bool uc_zoomed=uc_panel_draw_zoom(prim,vtx,n,npieces,uc_original_viewport,uc_zoom_viewport);
    if (uc_zoomed)
        glViewportIndexedf(0,uc_zoom_viewport.x,uc_zoom_viewport.y,uc_zoom_viewport.w,uc_zoom_viewport.h);
    GLenum mode;]=])
_uc_panel_zoom_replace([=[    else if (mode) glMultiDrawArrays(mode, firsts.data(), counts.data(), (GLsizei)npieces);]=]
                       [=[    else if (mode) glMultiDrawArrays(mode, firsts.data(), counts.data(), (GLsizei)npieces);
    // Restore the exact cached guest viewport, including when drawing quads.
    if (uc_zoomed)
        glViewportIndexedf(0,uc_original_viewport.x,uc_original_viewport.y,uc_original_viewport.w,uc_original_viewport.h);]=])
string(PREPEND _uc_video "#include \"pc_pad_panel_zoom.h\"\n")
message(STATUS "UC_PC_PAD_PANEL: optional draw-local zoom (UC_PC_PAD_PANEL_SCALE)")
