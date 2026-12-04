# Host read overlay: no changes to any extracted game file.
if(UC_PC_HOST)
    set(_uc_hud_original "${WIIKIT_RUNTIME}/disc.cpp")
    file(READ "${_uc_hud_original}" _uc_hud_disc)
    set(_uc_hud_anchor [=[        (void)got;]=])
    string(FIND "${_uc_hud_disc}" "${_uc_hud_anchor}" _uc_hud_first)
    string(FIND "${_uc_hud_disc}" "${_uc_hud_anchor}" _uc_hud_last REVERSE)
    if(_uc_hud_first LESS 0 OR NOT _uc_hud_first EQUAL _uc_hud_last)
        message(FATAL_ERROR "Unexpected WiiKit disc read overlay anchor")
    endif()
    string(REPLACE "${_uc_hud_anchor}" [=[        if (uc_pc_settings.hud_margin && uc_pc_hud_widescreen &&
            g_boot.size() >= 6 && std::memcmp(g_boot.data(),"RX9E69",6)==0 &&
            it->size==uc_hud_size && uc_hud_path(it->path)) {
            static std::string attempted_path;
            static std::vector<uint8_t> overlay;
            if (attempted_path != it->path) {
                attempted_path=it->path;
                overlay.clear();
                if (file_size(it->path)==uc_hud_size) {
                    auto candidate=slurp(it->path);
                    if (uc_hud_patch(candidate,uc_pc_settings.hud_margin))
                        overlay=std::move(candidate);
                }
                rt_log("UC_HUD_LAYOUT %s (margin=%d)",overlay.empty()?"identity mismatch; original retained":"verified overlay enabled",uc_pc_settings.hud_margin);
            }
            if (!overlay.empty()) uc_hud_copy(overlay,a-it->off,out+(a-off),got);
        }]=] _uc_hud_disc "${_uc_hud_disc}")
    string(PREPEND _uc_hud_disc "#include \"pc_hud_layout.h\"\n#include \"pc_settings.h\"\n#include <utility>\n")
    set(_uc_hud_generated "${CMAKE_CURRENT_BINARY_DIR}/uc_pc_disc.cpp")
    file(CONFIGURE OUTPUT "${_uc_hud_generated}" CONTENT "${_uc_hud_disc}" @ONLY)
    get_target_property(_uc_hud_sources wiikit_hw SOURCES)
    if(NOT _uc_hud_original IN_LIST _uc_hud_sources)
        message(FATAL_ERROR "Unexpected WiiKit disc source layout")
    endif()
    list(REMOVE_ITEM _uc_hud_sources "${_uc_hud_original}")
    set_property(TARGET wiikit_hw PROPERTY SOURCES "${_uc_hud_sources}")
    target_sources(wiikit_hw PRIVATE "${_uc_hud_generated}")
    target_include_directories(wiikit_hw PRIVATE "${CMAKE_CURRENT_LIST_DIR}")
endif()
