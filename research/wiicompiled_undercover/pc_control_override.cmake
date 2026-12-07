# Experimental exact-content override for the captured Classic artwork.
option(UC_PC_CONTROL_OVERRIDE "Allow private keyboard artwork test" OFF)
if(UC_PC_CONTROL_OVERRIDE)
    set(_uc_override_anchor [=[void exec(const std::vector<uint8_t>& data) {]=])
    string(FIND "${_uc_video}" "${_uc_override_anchor}" _uc_override_pos)
    if(_uc_override_pos LESS 0)
        message(FATAL_ERROR "Control override exec anchor missing")
    endif()
    string(REPLACE "${_uc_override_anchor}" [=[
std::vector<uint8_t> uc_load_control_art(const char* setting, size_t size, size_t legacy_size = 0, size_t intermediate_size = 0) {
    const char* path = std::getenv(setting);
    if (!path || !*path) return {};
    std::vector<uint8_t> pixels(size);
    FILE* file = std::fopen(path, "rb");
    if (!file) {
        rt_log("UC_CONTROL_ART cannot open %s", path);
        return {};
    }
    const size_t n = std::fread(pixels.data(), 1, size, file);
    const int extra = std::fgetc(file);
    const bool ok = (n == size || (legacy_size != 0 && n == legacy_size) ||
                     (intermediate_size != 0 && n == intermediate_size)) &&
                    extra == EOF && !std::ferror(file);
    std::fclose(file);
    if (!ok) {
        rt_log("UC_CONTROL_ART invalid mip chain size for %s", setting);
        return {};
    }
    pixels.resize(n);
    rt_log("UC_CONTROL_ART loaded %s (%zu bytes)", setting, n);
    return pixels;
}

const std::vector<uint8_t>& uc_control_art(int w, int h) {
    static const std::vector<uint8_t> empty;
    if (w == 256 && h == 256) {
        static const auto art = uc_load_control_art("UC_PC_CONTROL_ART", 349524);
        return art;
    }
    if (w == 512 && h == 128) {
        static const auto art = uc_load_control_art("UC_PC_AUTOSAVE_ART", 349532);
        return art;
    }
    if (w == 32 && h == 32) {
        static const auto art = uc_load_control_art("UC_PC_BACKSPACE_ART", 5460);
        return art;
    }
    return empty;
}

const std::vector<uint8_t>& uc_prompt_pack() {
    static const auto pack = [] {
        const char* classic = std::getenv("UC_CLASSIC_CONTROLLER");
        if (!classic || std::strcmp(classic,"1")!=0) return std::vector<uint8_t>{};
        return uc_load_control_art("UC_PC_PROMPT_ART", uc_prompt_size, uc_prompt_legacy_size, uc_prompt_v2_size);
    }();
    return pack;
}

int uc_control_levels(int w, int h) {
    return w == 512 && h == 128 ? 10 : w == 256 && h == 256 ? 9 : w == 32 && h == 32 ? 6 : 0;
}

bool uc_control_art_enabled(int w, int h) {
    return !uc_control_art(w,h).empty() ||
           (w == 32 && h == 32 && !uc_prompt_pack().empty());
}

const uint8_t* uc_control_select(const uint8_t* pixels, int w, int h) {
    if (!uc_control_levels(w,h) || !uc_control_art_enabled(w,h)) return nullptr;
    const uint64_t hash = uc_art_hash(pixels,(size_t)w*h*4);
    if (w == 32 && h == 32) {
        const auto& pack = uc_prompt_pack();
        const auto device=uc_pc_settings.control_device;
        static const bool full_menu_art=[] {
            const char* v=std::getenv("UC_PC_PAD_ART_FULL");
            return v && std::strcmp(v,"1")==0;
        }();
        const auto mask=uc_pc_racing_device(device) && !full_menu_art
            ?uc_prompt_pc_pad_mask:uc_prompt_all_mask;
        if (const auto* art = uc_prompt_select(pack.data(),pack.size(),w,h,hash,mask)) return art;
    }
    const auto& art = uc_control_art(w,h);
    if (art.empty()) return nullptr;
    const uint64_t expected = w == 512 ? 0xe3a992aa8aa069ddULL :
                              w == 256 ? 0xbc1b2ac103088bcaULL : 0xe19f0b7db7912c4dULL;
    return hash == expected ? art.data() : nullptr;
}

// Explicit owner-local test: read the actual GPU texture, just as F9 did.
void uc_control_apply_live() {
    if (!uc_control_art_enabled(256,256) && !uc_control_art_enabled(32,32) &&
        !uc_control_art_enabled(512,128)) {
        rt_log("UC_CONTROL_ART F8: no valid replacement; check environment and file");
        return;
    }
    std::vector<uint8_t> pixels(256u*256u*4u);
    size_t scanned = 0, matched = 0;
    for (auto& entry : texs) {
        const Tex& t = entry.second;
        if (!t.name || t.levels < 1 || t.levels > uc_control_levels(t.w,t.h)) continue;
        if (!uc_control_art_enabled(t.w,t.h)) continue;
        if (scanned >= 1024) break;
        ++scanned;
        const size_t bytes = (size_t)t.w * t.h * 4;
        glPixelStorei(GL_PACK_ALIGNMENT, 1);
        glGetTextureImage(t.name, 0, GL_RGBA, GL_UNSIGNED_BYTE,
                          (GLsizei)bytes, pixels.data());
        const auto* art = uc_control_select(pixels.data(),t.w,t.h);
        if (!art) continue;
        size_t off = 0;
        for (int l = 0; l < t.levels; ++l) {
            const int w = std::max(1, t.w >> l), h = std::max(1, t.h >> l);
            glTextureSubImage2D(t.name, l, 0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE,
                                art + off);
            off += (size_t)w * h * 4;
        }
        ++matched;
        rt_log("UC_CONTROL_ART F8: matched live id=%08X size=%dx%d levels=%d", entry.first, t.w,t.h,t.levels);
    }
    rt_log("UC_CONTROL_ART F8: scanned=%zu matched=%zu%s",
           scanned, matched, scanned == 1024 ? " (scan limit)" : "");
}

void exec(const std::vector<uint8_t>& data) {]=] _uc_video "${_uc_video}")
    set(_uc_override_upload [=[            ensure_tex(t, w, h, levels);
            for (int l = 0; l < levels; ++l) {]=])
    string(FIND "${_uc_video}" "${_uc_override_upload}" _uc_override_pos)
    if(_uc_override_pos LESS 0)
        message(FATAL_ERROR "Control override upload anchor missing")
    endif()
    string(REPLACE "${_uc_override_upload}" [=[            ensure_tex(t, w, h, levels);
            const uint8_t* art = nullptr;
            if (levels >= 1 && levels <= uc_control_levels(w,h) &&
                (size_t)(end - p) >= (size_t)w*h*4)
                art = uc_control_select(p,w,h);
            const bool control_art = art != nullptr;
            if (!art && p <= end) {
                art = uc_hero_probe_select(p,(size_t)(end-p),w,h,levels,uc_pc_settings.porsche_livery_ps2);
                if (art) rt_log("UC_HERO_PROBE matched texture id=%08X levels=%d", id, levels);
            }
            const bool replace = art != nullptr;
            size_t art_offset = 0;
            if (control_art) rt_log("UC_CONTROL_ART matched texture id=%08X levels=%d", id, levels);
            for (int l = 0; l < levels; ++l) {]=] _uc_video "${_uc_video}")
    set(_uc_override_pixels [=[                glTextureSubImage2D(t.name, l, 0, 0, lw, lh, GL_RGBA, GL_UNSIGNED_BYTE, p);
                p += (size_t)lw * lh * 4;]=])
    string(FIND "${_uc_video}" "${_uc_override_pixels}" _uc_override_pos)
    if(_uc_override_pos LESS 0)
        message(FATAL_ERROR "Control override pixel anchor missing")
    endif()
    string(REPLACE "${_uc_override_pixels}" [=[                glTextureSubImage2D(t.name, l, 0, 0, lw, lh, GL_RGBA, GL_UNSIGNED_BYTE,
                                    replace ? art + art_offset : p);
                const size_t level_bytes = (size_t)lw * lh * 4;
                art_offset += level_bytes;
                p += level_bytes;]=] _uc_video "${_uc_video}")
    set(_uc_override_f8 [=[            if (e.type == SDL_EVENT_KEY_DOWN && e.key.scancode == SDL_SCANCODE_F12 && !e.key.repeat)]=])
    string(FIND "${_uc_video}" "${_uc_override_f8}" _uc_override_pos)
    if(_uc_override_pos LESS 0)
        message(FATAL_ERROR "Control override F8 anchor missing")
    endif()
    string(REPLACE "${_uc_override_f8}" [=[            if (e.type == SDL_EVENT_KEY_DOWN && e.key.scancode == SDL_SCANCODE_F8 && !e.key.repeat)
                uc_control_apply_live();
            if (e.type == SDL_EVENT_KEY_DOWN && e.key.scancode == SDL_SCANCODE_F12 && !e.key.repeat)]=] _uc_video "${_uc_video}")
    string(PREPEND _uc_video "#include \"pc_prompt_art.h\"\n#include \"pc_hero_probe.h\"\n#include \"pc_settings.h\"\n")
    if(UC_PC_PAD_PANEL)
        set(_uc_panel_exec [=[void exec(const std::vector<uint8_t>& data) {]=])
        string(FIND "${_uc_video}" "${_uc_panel_exec}" _uc_panel_first)
        string(FIND "${_uc_video}" "${_uc_panel_exec}" _uc_panel_last REVERSE)
        if(_uc_panel_first LESS 0 OR NOT _uc_panel_first EQUAL _uc_panel_last)
            message(FATAL_ERROR "Pad panel exec anchor mismatch")
        endif()
        string(REPLACE "${_uc_panel_exec}" [=[
bool uc_panel_upload(Tex& t, uint32_t id, int w, int h, int levels,
                     const uint8_t*& p, const uint8_t* end) {
    if (!uc_pad_panel_enabled()) return false;
    static const auto panel=uc_load_control_art("UC_PC_PAD_PANEL_PATH",uc_panel_bytes);
    if (panel.empty()) return false;
    // Track the last successfully submitted panel texture; retire readiness
    // if the renderer reuses that ID for an unrelated upload.
    static uint32_t active_id=0;
    static bool active=false;
    const auto retire=[&] {
        if (active && active_id==id) {
            active=false;
            uc_pad_panel_uploaded.store(false,std::memory_order_release);
        }
    };
    if (w!=256 || h!=256 || levels<1 || levels>9 || p>end ||
        size_t(end-p)<256u*256u*4u ||
        uc_art_hash(p,256u*256u*4u)!=0xbc1b2ac103088bcaULL) {
        retire();
        return false;
    }
    size_t original_bytes=0;
    for(int l=0;l<levels;++l) original_bytes+=size_t(std::max(1,w>>l))*std::max(1,h>>l)*4;
    if(size_t(end-p)<original_bytes) {retire();return false;}
    const auto box=uc_panel_bounds(p);
    auto pixels=uc_panel_fit(panel.data(),panel.size(),box);
    if(pixels.empty()) {retire();return false;}
    // Use the original texture ID and normalized UVs, retaining its
    // level count. Consume exactly the original GX command payload.
    ensure_tex(t,uc_panel_atlas,uc_panel_atlas,levels);
    int side=uc_panel_atlas;
    for(int l=0;l<levels;++l) {
        glTextureSubImage2D(t.name,l,0,0,side,side,GL_RGBA,GL_UNSIGNED_BYTE,pixels.data());
        if(l+1<levels) {pixels=uc_panel_half(pixels,side);side/=2;}
    }
    p+=original_bytes;
    active_id=id;active=true;
    uc_pad_panel_uploaded.store(true,std::memory_order_release);
    rt_log("UC_PAD_PANEL uploaded id=%08X original_bbox=%d,%d,%d,%d atlas=%d levels=%d",id,box.x0,box.y0,box.x1,box.y1,uc_panel_atlas,levels);
    return true;
}

void exec(const std::vector<uint8_t>& data) {]=] _uc_video "${_uc_video}")
        set(_uc_panel_upload [=[            ensure_tex(t, w, h, levels);
            const uint8_t* art = nullptr;]=])
        string(FIND "${_uc_video}" "${_uc_panel_upload}" _uc_panel_first)
        string(FIND "${_uc_video}" "${_uc_panel_upload}" _uc_panel_last REVERSE)
        if(_uc_panel_first LESS 0 OR NOT _uc_panel_first EQUAL _uc_panel_last)
            message(FATAL_ERROR "Pad panel upload anchor mismatch")
        endif()
        string(REPLACE "${_uc_panel_upload}" [=[            if (uc_panel_upload(t,id,w,h,levels,p,end)) {
                map_src[m]=id;
                break;
            }
            ensure_tex(t, w, h, levels);
            const uint8_t* art = nullptr;]=] _uc_video "${_uc_video}")
        string(PREPEND _uc_video "#include \"pc_pad_panel.h\"\n")
        include("${CMAKE_CURRENT_LIST_DIR}/pc_pad_panel_zoom.cmake")
    endif()
    message(STATUS "UC_PC_CONTROL_OVERRIDE enabled (private artwork and UC_PC_PROMPT_ART, F8 live test)")
endif()
