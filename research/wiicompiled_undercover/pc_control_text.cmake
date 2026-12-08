# Optional owner-local translated string-render hook. No generated game
# code is committed; verify a unique original callsite in its owning function.
option(UC_PC_CONTROL_TEXT "Enable experimental PC controls-screen label override" OFF)
if(UC_PC_CONTROL_TEXT)
    get_target_property(_uc_text_sources recomp SOURCES)
    set(_uc_text_owner "")
    set(_uc_text_fn_start "void f_801B3C08(PPCContext& c) {")
    set(_uc_text_call "    c.lr = 0x801B3CC4u; f_801B3E4C(c);")
    foreach(_uc_src IN LISTS _uc_text_sources)
        get_filename_component(_uc_name "${_uc_src}" NAME)
        if(NOT _uc_name MATCHES "^recomp_[0-9]+[.]cpp$")
            continue()
        endif()
        if(IS_ABSOLUTE "${_uc_src}")
            set(_uc_path "${_uc_src}")
        else()
            set(_uc_path "${CMAKE_CURRENT_SOURCE_DIR}/${_uc_src}")
        endif()
        file(READ "${_uc_path}" _uc_text_candidate)
        string(REPLACE "\r\n" "\n" _uc_text_candidate "${_uc_text_candidate}")
        string(FIND "${_uc_text_candidate}" "${_uc_text_fn_start}" _uc_text_pos)
        if(_uc_text_pos LESS 0)
            continue()
        endif()
        if(NOT _uc_text_owner STREQUAL "")
            message(FATAL_ERROR "Duplicate controls text owner")
        endif()
        set(_uc_text_owner "${_uc_src}")
        set(_uc_text_source "${_uc_text_candidate}")
    endforeach()
    if(_uc_text_owner STREQUAL "")
        message(FATAL_ERROR "Controls text owner not found")
    endif()
    string(FIND "${_uc_text_source}" "${_uc_text_fn_start}" _uc_text_pos)
    string(SUBSTRING "${_uc_text_source}" ${_uc_text_pos} -1 _uc_text_tail)
    string(FIND "${_uc_text_tail}" "\n}\n" _uc_text_end)
    if(_uc_text_end LESS 0)
        message(FATAL_ERROR "Controls text function boundary missing")
    endif()
    math(EXPR _uc_text_size "${_uc_text_end}+2")
    string(SUBSTRING "${_uc_text_tail}" 0 ${_uc_text_size} _uc_text_fn)
    string(FIND "${_uc_text_fn}" "${_uc_text_call}" _uc_text_first)
    string(FIND "${_uc_text_fn}" "${_uc_text_call}" _uc_text_last REVERSE)
    if(_uc_text_first LESS 0 OR NOT _uc_text_first EQUAL _uc_text_last)
        message(FATAL_ERROR "Unexpected RenderString callsite")
    endif()
    # Original RenderString saves FEString in r28 and passes SP+216 and
    # a capacity of 1024 to GetStringToRender. Its call preserves r28/SP.
    string(REPLACE "${_uc_text_call}" [=[    c.lr = 0x801B3CC4u; f_801B3E4C(c);
    if (uc_missing_trace_enabled() && uc_pc_control_ram(c.r[1],2320u)) {
        static UcMissingTrace trace;
        trace.observe(c.r[28],c.r[1]+216u,
            [](uint32_t a) { return ld32(a); },
            [](uint32_t a) { return ld16(a); },
            [] { return uc_missing_package([](uint32_t a) { return ld32(a); },
                [](uint32_t a) { return ld8(a); }); },
            [](const UcMissingKey& k,bool full) {
                std::fprintf(stderr,"UC_MISSING_STRING guid=%08X object=%08X language=%08X package=%s%s\n",
                    (unsigned)k.guid,(unsigned)k.object,(unsigned)k.language,
                    k.package[0]?k.package.data():"unknown",full?" trace_limit":"");
            });
    }
    if (uc_song_overlay_enabled() && uc_pc_control_ram(c.r[1],2320u)) {
        const bool hidden = uc_song_overlay_apply(c.r[28],c.r[1]+216u,
            [](uint32_t a) { return ld32(a); },
            [](uint32_t a) { return ld16(a); },
            [] { return uc_song_overlay_context(uc_missing_package([](uint32_t a) { return ld32(a); },
                [](uint32_t a) { return ld8(a); }),uc_song_overlay_options_enabled()); },
            [](uint32_t a,uint16_t v) { st16(a,v); });
        if (hidden) {
            static unsigned notices=0;
            if (notices<8) {
                ++notices;
                std::fprintf(stderr,"UC_SONG_OVERLAY suppressed fallback object=%08X\n",
                    (unsigned)ld32(c.r[28]+16u));
            }
        }
    }
    if (uc_pc_control_text_enabled() || uc_pc_frontend_enabled()) {
        const uint32_t sp = c.r[1];
        if (uc_pc_control_ram(sp, 2320u)) {
            const bool changed = uc_pc_control_text_enabled() &&
                uc_pc_control_text_apply(c.r[28], sp+216u,
                [](uint32_t a) { return ld32(a); },
                [](uint32_t a, uint16_t v) { st16(a,v); });
            const uint32_t obj = c.r[28];
            const bool loading_active = uc_pc_autosave_notice_enabled() &&
                !(obj & 3u) && uc_pc_control_ram(obj,104u) &&
                uc_pc_intro_text_candidate(ld32(obj+16u),ld32(obj+100u)) &&
                uc_pc_loading_in_control([](uint32_t a) { return ld32(a); },
                                         [](uint32_t a) { return ld8(a); });
            const bool frontend_changed = uc_pc_frontend_enabled() &&
                uc_pc_frontend_text_apply(c.r[28], sp+216u,
                    [](uint32_t a) { return ld32(a); },
                    [](uint32_t a) { return ld16(a); },
                    [](uint32_t a, uint16_t v) { st16(a,v); }, loading_active);
            if (frontend_changed) {
                static unsigned notices = 0;
                if (notices < 8) {
                    ++notices;
                    std::fprintf(stderr, "UC_FRONTEND_TEXT patched object=%08X\n",
                                 (unsigned)ld32(c.r[28]+16u));
                }
            }
            if (changed) {
                static unsigned notices = 0;
                if (notices < 8) {
                    ++notices;
                    std::fprintf(stderr, "UC_CONTROL_TEXT patched object=%08X\n",
                                 (unsigned)ld32(c.r[28]+16u));
                }
            }
        }
    }]=] _uc_text_patched "${_uc_text_fn}")
    string(REPLACE "${_uc_text_fn}" "${_uc_text_patched}" _uc_text_source "${_uc_text_source}")
    string(PREPEND _uc_text_source "#include \"pc_control_text.h\"\n#include \"pc_missing_string.h\"\n#include \"pc_song_overlay.h\"\n")
    set(_uc_text_generated "${CMAKE_CURRENT_BINARY_DIR}/uc_pc_control_text.cpp")
    file(CONFIGURE OUTPUT "${_uc_text_generated}" CONTENT "${_uc_text_source}" @ONLY)
    list(REMOVE_ITEM _uc_text_sources "${_uc_text_owner}")
    set_property(TARGET recomp PROPERTY SOURCES "${_uc_text_sources}")
    target_sources(recomp PRIVATE "${_uc_text_generated}")
    target_include_directories(recomp PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${CMAKE_CURRENT_LIST_DIR}")
    message(STATUS "UC_PC_CONTROL_TEXT: optional label override in ${_uc_text_owner}")
endif()
