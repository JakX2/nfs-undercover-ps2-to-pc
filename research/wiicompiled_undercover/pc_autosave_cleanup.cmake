# Applied after pc_control_text.cmake, which may have rewritten this shard.
if(UC_PC_CONTROL_TEXT)
    get_target_property(_uc_intro_sources recomp SOURCES)
    set(_uc_intro_owner "")
    set(_uc_intro_anchor "void f_801B3F04(PPCContext& c) {")
    foreach(_uc_src IN LISTS _uc_intro_sources)
        get_filename_component(_uc_name "${_uc_src}" NAME)
        if(NOT _uc_name MATCHES "^recomp_[0-9]+[.]cpp$" AND
           NOT _uc_name STREQUAL "uc_pc_control_text.cpp")
            continue()
        endif()
        if(IS_ABSOLUTE "${_uc_src}")
            set(_uc_path "${_uc_src}")
        else()
            set(_uc_path "${CMAKE_CURRENT_SOURCE_DIR}/${_uc_src}")
        endif()
        file(READ "${_uc_path}" _uc_intro_candidate)
        string(REPLACE "\r\n" "\n" _uc_intro_candidate "${_uc_intro_candidate}")
        string(FIND "${_uc_intro_candidate}" "${_uc_intro_anchor}" _uc_intro_pos)
        if(_uc_intro_pos LESS 0)
            continue()
        endif()
        if(NOT _uc_intro_owner STREQUAL "")
            message(FATAL_ERROR "Duplicate autosave render owner")
        endif()
        set(_uc_intro_owner "${_uc_src}")
        set(_uc_intro_source "${_uc_intro_candidate}")
    endforeach()
    if(_uc_intro_owner STREQUAL "")
        message(FATAL_ERROR "Autosave RenderObject owner not found")
    endif()
    string(FIND "${_uc_intro_source}" "${_uc_intro_anchor}" _uc_intro_first)
    string(FIND "${_uc_intro_source}" "${_uc_intro_anchor}" _uc_intro_last REVERSE)
    if(NOT _uc_intro_first EQUAL _uc_intro_last)
        message(FATAL_ERROR "Ambiguous autosave RenderObject entry")
    endif()
    # Original RenderObject(cFEngRender*, FEObject*) receives object in r4.
    # Skip only the two identified image draws, including their cached path.
    # Do not change visibility flags, input handling, or original load state.
    string(REPLACE "${_uc_intro_anchor}" [=[void f_801B3F04(PPCContext& c) {
#if defined(UC_PC_PAD_PANEL_BUILD)
    if (uc_pad_panel_enabled() && uc_pad_panel_uploaded.load(std::memory_order_acquire)) {
        const auto obj=c.r[4];
        if (!(obj&3u) && uc_pc_control_ram(obj,28u) &&
            uc_panel_hide_identity(ld32(obj+12u),ld32(obj+16u),ld32(obj+24u)) &&
            uc_pc_package_in_control([](uint32_t a){return ld32(a);},
                                     [](uint32_t a){return ld8(a);},"FeControllerConfig_Rev.fng")) {
            return;
        }
    }
#endif
    if (uc_pad_layout_trace_enabled()) {
        static thread_local UcPadLayoutTrace trace;
        trace.observe(c.r[4],
            [](uint32_t a){return ld32(a);},
            [](uint32_t a){return ld8(a);},
            [](const UcPadLayoutKey& k,bool full){
                std::fprintf(stderr,"UC_PAD_LAYOUT guid=%08X object=%08X type=%u language=%08X%s\n",
                    unsigned(k.guid),unsigned(k.hash),unsigned(k.type),unsigned(k.language),full?" limit":"");
            });
    }
    if (uc_pc_control_text_enabled() &&
        uc_pc_unused_control_candidate(c.r[4], [](uint32_t a) { return ld32(a); }) &&
        uc_pc_package_in_control([](uint32_t a) { return ld32(a); },
                                 [](uint32_t a) { return ld8(a); },
                                 "FeControllerConfig_Rev.fng")) {
        return;
    }
    if (uc_pc_autosave_notice_enabled() &&
        uc_pc_intro_image_candidate(c.r[4], [](uint32_t a) { return ld32(a); }) &&
        uc_pc_loading_in_control([](uint32_t a) { return ld32(a); },
                                 [](uint32_t a) { return ld8(a); })) {
        return;
    }]=] _uc_intro_source "${_uc_intro_source}")
    string(PREPEND _uc_intro_source "#include \"pc_control_text.h\"\n#include \"pc_pad_layout_trace.h\"\n")
    if(UC_PC_PAD_PANEL)
        string(PREPEND _uc_intro_source "#define UC_PC_PAD_PANEL_BUILD 1\n#include \"pc_pad_panel.h\"\n#include \"pc_pad_panel_hide.h\"\n")
    endif()
    set(_uc_intro_generated "${CMAKE_CURRENT_BINARY_DIR}/uc_pc_autosave_cleanup.cpp")
    file(CONFIGURE OUTPUT "${_uc_intro_generated}" CONTENT "${_uc_intro_source}" @ONLY)
    list(REMOVE_ITEM _uc_intro_sources "${_uc_intro_owner}")
    set_property(TARGET recomp PROPERTY SOURCES "${_uc_intro_sources}")
    target_sources(recomp PRIVATE "${_uc_intro_generated}")
    target_include_directories(recomp PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${CMAKE_CURRENT_LIST_DIR}")
    message(STATUS "UC_PC_AUTOSAVE_NOTICE: scoped reminder image suppression")
endif()
