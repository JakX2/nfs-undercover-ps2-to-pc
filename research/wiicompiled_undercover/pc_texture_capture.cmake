# Owner-local texture identification, no asset replacement.
option(UC_PC_TEX_CAPTURE "Enable private F9 texture identification capture" OFF)
if(UC_PC_TEX_CAPTURE)
    function(_uc_capture_replace old new)
        string(FIND "${_uc_video}" "${old}" pos)
        if(pos LESS 0)
            message(FATAL_ERROR "Texture capture anchor missing: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" updated "${_uc_video}")
        set(_uc_video "${updated}" PARENT_SCOPE)
    endfunction()
    _uc_capture_replace([=[void bind_textures() {]=] [=[
bool uc_capture_active = false;
bool uc_capture_small = false;
std::filesystem::path uc_capture_dir;
uint64_t uc_capture_start_frame = 0;
Clock::time_point uc_capture_deadline;
std::unordered_set<uint32_t> uc_capture_seen;
size_t uc_capture_bytes = 0;

void uc_capture_finish() {
    if (!uc_capture_active) return;
    uc_capture_active = false;
    rt_log("UC_TEX_CAPTURE finished: %zu textures attempted, %zu RGBA bytes, %s",
           uc_capture_seen.size(), uc_capture_bytes, uc_capture_dir.string().c_str());
}

void uc_capture_start(bool small = false) {
    const char* root = std::getenv("UC_PC_TEX_CAPTURE_DIR");
    if (!root || !*root || uc_capture_active) return;
    try {
        std::filesystem::create_directories(root);
        bool made = false;
        for (int i = 1; i <= 999; ++i) {
            auto dir = std::filesystem::path(root) / ((small ? "prompts-" : "capture-") + std::to_string(i));
            if (std::filesystem::create_directory(dir)) {
                uc_capture_dir = dir;
                made = true;
                break;
            }
        }
        if (!made) {
            rt_log("UC_TEX_CAPTURE no unused capture directory");
            return;
        }
        uc_capture_small = small;
        uc_capture_seen.clear();
        uc_capture_bytes = 0;
        uc_capture_start_frame = cnt.frames;
        uc_capture_deadline = Clock::now() + std::chrono::seconds(small ? 5 : 3);
        uc_capture_active = true;
        rt_log("UC_TEX_CAPTURE started (%s): %s", small ? "small textures" : "all textures", uc_capture_dir.string().c_str());
    } catch (const std::exception& e) {
        rt_log("UC_TEX_CAPTURE setup failed: %s", e.what());
    }
}

void uc_capture_maps(uint32_t used) {
    if (!uc_capture_active) return;
    if (cnt.frames - uc_capture_start_frame >= 3 || Clock::now() >= uc_capture_deadline) {
        uc_capture_finish();
        return;
    }
    for (int m = 0; m < 8; ++m) {
        if (!(used >> m & 1) || (map_src[m] >> 32)) continue;
        const uint32_t id = (uint32_t)map_src[m];
        auto it = texs.find(id);
        if (it == texs.end()) continue;
        const Tex& t = it->second;
        const int max_dim = uc_capture_small ? 128 : 1024;
        if (!t.name || t.w <= 0 || t.h <= 0 || t.w > max_dim || t.h > max_dim) continue;
        if (uc_capture_seen.count(id)) continue;
        const size_t bytes = (size_t)t.w * t.h * 4;
        const size_t max_count = uc_capture_small ? 512 : 128;
        const size_t max_bytes = (uc_capture_small ? 32u : 64u)*1024u*1024u;
        if (Clock::now() >= uc_capture_deadline ||
            uc_capture_seen.size() >= max_count || bytes > max_bytes - uc_capture_bytes) {
            uc_capture_finish();
            return;
        }
        if (!uc_capture_seen.insert(id).second) continue;
        try {
            std::vector<uint8_t> px(bytes);
            // Same pack convention and readback API as the original renderer.
            glGetTextureImage(t.name, 0, GL_RGBA, GL_UNSIGNED_BYTE, (GLsizei)bytes, px.data());
            char name[96];
            std::snprintf(name, sizeof name, "tex_%08X_%dx%d.png", id, t.w, t.h);
            write_png((uc_capture_dir / name).string(), t.w, t.h, px.data());
            uc_capture_bytes += bytes;
        } catch (const std::exception& e) {
            rt_log("UC_TEX_CAPTURE write failed: %s", e.what());
            uc_capture_finish();
            return;
        }
    }
}

void bind_textures() {]=])
    _uc_capture_replace([=[    uint32_t used = used_maps();]=] [=[    uint32_t used = used_maps();
    if (uc_capture_active) uc_capture_maps(used);]=])
    _uc_capture_replace([=[            if (e.type == SDL_EVENT_KEY_DOWN && e.key.scancode == SDL_SCANCODE_F12 && !e.key.repeat)]=] [=[            if (e.type == SDL_EVENT_KEY_DOWN && e.key.scancode == SDL_SCANCODE_F7 && !e.key.repeat)
                uc_capture_start(true);
            if (e.type == SDL_EVENT_KEY_DOWN && e.key.scancode == SDL_SCANCODE_F9 && !e.key.repeat)
                uc_capture_start(false);
            if (e.type == SDL_EVENT_KEY_DOWN && e.key.scancode == SDL_SCANCODE_F12 && !e.key.repeat)]=])
    _uc_capture_replace([=[        warm_poll();]=] [=[        if (uc_capture_active && (cnt.frames - uc_capture_start_frame >= 3 ||
                                  Clock::now() >= uc_capture_deadline))
            uc_capture_finish();
        warm_poll();]=])
    message(STATUS "UC_PC_TEX_CAPTURE: enabled (F7 small / F9 all with UC_PC_TEX_CAPTURE_DIR)")
endif()
