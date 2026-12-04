# Hide only the Nintendo licensing group in the original splash package,
# using the same game API as the original splash constructor.
option(UC_PC_TITLE_CLEANUP "Enable optional PC title-screen cleanup" OFF)
if(UC_PC_TITLE_CLEANUP)
    get_target_property(_uc_title_sources recomp SOURCES)
    set(_uc_title_owner "")
    set(_uc_title_start "void f_80463518(PPCContext& c) {")
    set(_uc_title_call "    c.lr = 0x80463744u; f_801A73A8(c);")
    foreach(_uc_src IN LISTS _uc_title_sources)
        get_filename_component(_uc_name "${_uc_src}" NAME)
        if(NOT _uc_name MATCHES "^recomp_[0-9]+[.]cpp$")
            continue()
        endif()
        if(IS_ABSOLUTE "${_uc_src}")
            set(_uc_path "${_uc_src}")
        else()
            set(_uc_path "${CMAKE_CURRENT_SOURCE_DIR}/${_uc_src}")
        endif()
        file(READ "${_uc_path}" _uc_title_candidate)
        string(REPLACE "\r\n" "\n" _uc_title_candidate "${_uc_title_candidate}")
        string(FIND "${_uc_title_candidate}" "${_uc_title_start}" _uc_title_pos)
        if(_uc_title_pos LESS 0)
            continue()
        endif()
        if(NOT _uc_title_owner STREQUAL "")
            message(FATAL_ERROR "Duplicate splash constructor owner")
        endif()
        set(_uc_title_owner "${_uc_src}")
        set(_uc_title_source "${_uc_title_candidate}")
    endforeach()
    if(_uc_title_owner STREQUAL "")
        message(FATAL_ERROR "Splash constructor owner not found")
    endif()
    string(FIND "${_uc_title_source}" "${_uc_title_start}" _uc_title_pos)
    string(SUBSTRING "${_uc_title_source}" ${_uc_title_pos} -1 _uc_title_tail)
    string(FIND "${_uc_title_tail}" "\n}\n" _uc_title_end)
    if(_uc_title_end LESS 0)
        message(FATAL_ERROR "Splash constructor boundary missing")
    endif()
    math(EXPR _uc_title_size "${_uc_title_end}+2")
    string(SUBSTRING "${_uc_title_tail}" 0 ${_uc_title_size} _uc_title_fn)
    string(FIND "${_uc_title_fn}" "${_uc_title_call}" _uc_title_first)
    string(FIND "${_uc_title_fn}" "${_uc_title_call}" _uc_title_last REVERSE)
    if(_uc_title_first LESS 0 OR NOT _uc_title_first EQUAL _uc_title_last)
        message(FATAL_ERROR "Unexpected final splash visibility call")
    endif()
    string(REPLACE "${_uc_title_call}" [=[    c.lr = 0x80463744u; f_801A73A8(c);
    if (uc_pc_frontend_enabled() && !(c.r[31] & 3u) &&
        uc_pc_control_ram(c.r[31],16u)) {
        const PPCContext saved = c;
        c.r[3] = ld32(c.r[31]+12u);
        c.r[4] = 0xdac02886u; // licensing group in DEMO_SPLASH.fng
        c.lr = 0x80463744u;
        f_801A736C(c); // FE::Object::FindGroup(package, hash)
        const uint32_t group = c.r[3];
        if (!(group & 3u) && uc_pc_control_ram(group,32u) &&
            ld32(group+16u)==0xdac02886u && ld32(group+24u)==5u) {
            c.r[4] = 0;
            c.lr = 0x80463744u;
            f_801A73A8(c); // FE::Object::SetVisibility(group, false)
            std::fprintf(stderr,"UC_FRONTEND_TITLE hidden licensing group\n");
        }
        c = saved;
    }]=] _uc_title_patched "${_uc_title_fn}")
    string(REPLACE "${_uc_title_fn}" "${_uc_title_patched}" _uc_title_source "${_uc_title_source}")
    string(PREPEND _uc_title_source "#include \"pc_control_text.h\"\n")
    set(_uc_title_generated "${CMAKE_CURRENT_BINARY_DIR}/uc_pc_title_cleanup.cpp")
    file(CONFIGURE OUTPUT "${_uc_title_generated}" CONTENT "${_uc_title_source}" @ONLY)
    list(REMOVE_ITEM _uc_title_sources "${_uc_title_owner}")
    set_property(TARGET recomp PROPERTY SOURCES "${_uc_title_sources}")
    target_sources(recomp PRIVATE "${_uc_title_generated}")
    target_include_directories(recomp PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${CMAKE_CURRENT_LIST_DIR}")
    message(STATUS "UC_PC_TITLE_CLEANUP: optional licensing group hide in ${_uc_title_owner}")
endif()
