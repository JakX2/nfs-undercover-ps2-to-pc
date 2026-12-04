# Experimental exact-content override for the captured Classic artwork.
option(UC_PC_CONTROL_OVERRIDE "Allow private keyboard artwork test" OFF)
if(UC_PC_CONTROL_OVERRIDE)
    set(_uc_override_anchor [=[void exec(const std::vector<uint8_t>& data) {]=])
    string(FIND "${_uc_video}" "${_uc_override_anchor}" _uc_override_pos)
    if(_uc_override_pos LESS 0)
        message(FATAL_ERROR "Control override exec anchor missing")
    endif()
    string(REPLACE "${_uc_override_anchor}" [=[
std::vector<uint8_t> uc_load_control_art(const char* setting, size_t size) {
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
    const bool ok = n == size && extra == EOF && !std::ferror(file);
    std::fclose(file);
    if (!ok) {
        rt_log("UC_CONTROL_ART invalid mip chain size for %s", setting);
        return {};
    }
    rt_log("UC_CONTROL_ART loaded %s", setting);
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

int uc_control_levels(int w, int h) {
    return w == 512 && h == 128 ? 10 : w == 256 && h == 256 ? 9 : w == 32 && h == 32 ? 6 : 0;
}

bool uc_control_match(const uint8_t* pixels, int w, int h) {
    if (!uc_control_levels(w,h)) return false;
    uint64_t hash = 0xcbf29ce484222325ULL;
    for (size_t i = 0; i < (size_t)w * h * 4; ++i) {
        hash ^= pixels[i];
        hash *= 0x100000001b3ULL;
    }
    return hash == (w == 512 ? 0xe3a992aa8aa069ddULL : w == 256 ? 0xbc1b2ac103088bcaULL : 0xe19f0b7db7912c4dULL);
}

// Explicit owner-local test: read the actual GPU texture, just as F9 did.
void uc_control_apply_live() {
    if (uc_control_art(256,256).empty() && uc_control_art(32,32).empty() && uc_control_art(512,128).empty()) {
        rt_log("UC_CONTROL_ART F8: no valid replacement; check environment and file");
        return;
    }
    std::vector<uint8_t> pixels(256u*256u*4u);
    size_t scanned = 0, matched = 0, already = 0;
    for (auto& entry : texs) {
        const Tex& t = entry.second;
        if (!t.name || t.levels < 1 || t.levels > uc_control_levels(t.w,t.h)) continue;
        const auto& art = uc_control_art(t.w,t.h);
        if (art.empty()) continue;
        if (scanned >= 1024) break;
        ++scanned;
        const size_t bytes = (size_t)t.w * t.h * 4;
        glPixelStorei(GL_PACK_ALIGNMENT, 1);
        glGetTextureImage(t.name, 0, GL_RGBA, GL_UNSIGNED_BYTE,
                          (GLsizei)bytes, pixels.data());
        if (std::memcmp(pixels.data(), art.data(), bytes) == 0) {
            ++already;
            continue;
        }
        if (!uc_control_match(pixels.data(),t.w,t.h)) continue;
        size_t off = 0;
        for (int l = 0; l < t.levels; ++l) {
            const int w = std::max(1, t.w >> l), h = std::max(1, t.h >> l);
            glTextureSubImage2D(t.name, l, 0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE,
                                art.data() + off);
            off += (size_t)w * h * 4;
        }
        ++matched;
        rt_log("UC_CONTROL_ART F8: matched live id=%08X size=%dx%d levels=%d", entry.first, t.w,t.h,t.levels);
    }
    rt_log("UC_CONTROL_ART F8: scanned=%zu matched=%zu already=%zu%s",
           scanned, matched, already, scanned == 1024 ? " (scan limit)" : "");
}

void exec(const std::vector<uint8_t>& data) {]=] _uc_video "${_uc_video}")
    set(_uc_override_upload [=[            ensure_tex(t, w, h, levels);
            for (int l = 0; l < levels; ++l) {]=])
    string(FIND "${_uc_video}" "${_uc_override_upload}" _uc_override_pos)
    if(_uc_override_pos LESS 0)
        message(FATAL_ERROR "Control override upload anchor missing")
    endif()
    string(REPLACE "${_uc_override_upload}" [=[            ensure_tex(t, w, h, levels);
            const auto& art = uc_control_art(w,h);
            const bool replace = !art.empty() &&
                levels >= 1 && levels <= uc_control_levels(w,h) &&
                (size_t)(end - p) >= (size_t)w*h*4 && uc_control_match(p,w,h);
            size_t art_offset = 0;
            if (replace) rt_log("UC_CONTROL_ART matched texture id=%08X levels=%d", id, levels);
            for (int l = 0; l < levels; ++l) {]=] _uc_video "${_uc_video}")
    set(_uc_override_pixels [=[                glTextureSubImage2D(t.name, l, 0, 0, lw, lh, GL_RGBA, GL_UNSIGNED_BYTE, p);
                p += (size_t)lw * lh * 4;]=])
    string(FIND "${_uc_video}" "${_uc_override_pixels}" _uc_override_pos)
    if(_uc_override_pos LESS 0)
        message(FATAL_ERROR "Control override pixel anchor missing")
    endif()
    string(REPLACE "${_uc_override_pixels}" [=[                glTextureSubImage2D(t.name, l, 0, 0, lw, lh, GL_RGBA, GL_UNSIGNED_BYTE,
                                    replace ? art.data() + art_offset : p);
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
    message(STATUS "UC_PC_CONTROL_OVERRIDE enabled (private UC_PC_CONTROL_ART / UC_PC_BACKSPACE_ART, F8 live test)")
endif()
