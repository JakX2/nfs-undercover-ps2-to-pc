# Experimental exact-content override for the captured Classic artwork.
option(UC_PC_CONTROL_OVERRIDE "Allow private keyboard artwork test" OFF)
if(UC_PC_CONTROL_OVERRIDE)
    set(_uc_override_anchor [=[void exec(const std::vector<uint8_t>& data) {]=])
    string(FIND "${_uc_video}" "${_uc_override_anchor}" _uc_override_pos)
    if(_uc_override_pos LESS 0)
        message(FATAL_ERROR "Control override exec anchor missing")
    endif()
    string(REPLACE "${_uc_override_anchor}" [=[
const std::vector<uint8_t>& uc_control_art() {
    static const std::vector<uint8_t> art = [] {
        const char* path = std::getenv("UC_PC_CONTROL_ART");
        if (!path || !*path) return std::vector<uint8_t>{};
        constexpr size_t size = 349524; // complete 256x256 RGBA8 mip chain
        std::vector<uint8_t> pixels(size);
        FILE* file = std::fopen(path, "rb");
        if (!file) {
            rt_log("UC_CONTROL_ART cannot open %s", path);
            return std::vector<uint8_t>{};
        }
        const size_t n = std::fread(pixels.data(), 1, size, file);
        const int extra = std::fgetc(file);
        const bool ok = n == size && extra == EOF && !std::ferror(file);
        std::fclose(file);
        if (!ok) {
            rt_log("UC_CONTROL_ART invalid mip chain size");
            return std::vector<uint8_t>{};
        }
        rt_log("UC_CONTROL_ART loaded private test artwork");
        return pixels;
    }();
    return art;
}

bool uc_control_match(const uint8_t* pixels) {
    // Match the exact decoded base level observed in RX9E69 owner capture 7.
    uint64_t hash = 0xcbf29ce484222325ULL;
    for (size_t i = 0; i < 256u * 256u * 4u; ++i) {
        hash ^= pixels[i];
        hash *= 0x100000001b3ULL;
    }
    return hash == 0xbc1b2ac103088bcaULL;
}

// Explicit, owner-local test: read the actual GPU texture, just as F9
// did. This avoids relying on the upload bytes matching the readback.
void uc_control_apply_live() {
    const auto& art = uc_control_art();
    if (art.empty()) {
        rt_log("UC_CONTROL_ART F8: no valid replacement; check environment and file");
        return;
    }
    std::vector<uint8_t> pixels(256u*256u*4u);
    size_t scanned = 0, matched = 0, already = 0;
    for (auto& entry : texs) {
        const Tex& t = entry.second;
        if (!t.name || t.w != 256 || t.h != 256 || t.levels < 1 || t.levels > 9) continue;
        if (scanned >= 512) break;
        ++scanned;
        glPixelStorei(GL_PACK_ALIGNMENT, 1);
        glGetTextureImage(t.name, 0, GL_RGBA, GL_UNSIGNED_BYTE,
                          (GLsizei)pixels.size(), pixels.data());
        if (std::memcmp(pixels.data(), art.data(), pixels.size()) == 0) {
            ++already;
            continue;
        }
        if (!uc_control_match(pixels.data())) continue;
        size_t off = 0;
        for (int l = 0; l < t.levels; ++l) {
            const int w = std::max(1, t.w >> l), h = std::max(1, t.h >> l);
            glTextureSubImage2D(t.name, l, 0, 0, w, h, GL_RGBA, GL_UNSIGNED_BYTE,
                                art.data() + off);
            off += (size_t)w * h * 4;
        }
        ++matched;
        rt_log("UC_CONTROL_ART F8: matched live id=%08X levels=%d", entry.first, t.levels);
    }
    rt_log("UC_CONTROL_ART F8: scanned=%zu matched=%zu already=%zu%s",
           scanned, matched, already, scanned == 512 ? " (scan limit)" : "");
}

void exec(const std::vector<uint8_t>& data) {]=] _uc_video "${_uc_video}")
    set(_uc_override_upload [=[            ensure_tex(t, w, h, levels);
            for (int l = 0; l < levels; ++l) {]=])
    string(FIND "${_uc_video}" "${_uc_override_upload}" _uc_override_pos)
    if(_uc_override_pos LESS 0)
        message(FATAL_ERROR "Control override upload anchor missing")
    endif()
    string(REPLACE "${_uc_override_upload}" [=[            ensure_tex(t, w, h, levels);
            const auto& art = uc_control_art();
            const bool replace = !art.empty() && w == 256 && h == 256 &&
                levels >= 1 && levels <= 9 && (size_t)(end - p) >= 256u*256u*4u &&
                uc_control_match(p);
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
    message(STATUS "UC_PC_CONTROL_OVERRIDE enabled (private UC_PC_CONTROL_ART, F8 live test)")
endif()
