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
    string(REPLACE "${_uc_hud_anchor}" [=[        if (uc_pc_settings.hud_margin && uc_hud_path(it->path)) {
            static std::string attempted_path;
            static std::vector<uint8_t> overlay;
            if (attempted_path != it->path) {
                attempted_path=it->path;
                overlay.clear();
                const auto disk_size = file_size(it->path);
                const bool correct_disc = g_boot.size() >= 6 && std::memcmp(g_boot.data(),"RX9E69",6)==0;
                rt_log("UC_HUD_LAYOUT read candidate %s region=%llu disk=%llu widescreen=%d disc_match=%d", it->path.c_str(), (unsigned long long)it->size, (unsigned long long)disk_size, int(uc_pc_hud_widescreen), int(correct_disc));
                if (uc_pc_hud_widescreen && correct_disc && it->size==uc_hud_size && disk_size==uc_hud_size) {
                    auto candidate=slurp(it->path);
                    if (uc_hud_patch(candidate,uc_pc_settings.hud_margin))
                        overlay=std::move(candidate);
                }
                rt_log("UC_HUD_LAYOUT %s (margin=%d)",overlay.empty()?"activation or identity mismatch; original retained":"verified overlay enabled",uc_pc_settings.hud_margin);
            }
            if (!overlay.empty()) uc_hud_copy(overlay,a-it->off,out+(a-off),got);
        }]=] _uc_hud_disc "${_uc_hud_disc}")
    set(_uc_hud_table_anchor [=[    std::sort(g_regions.begin(), g_regions.end(), [](const Region& a, const Region& b) { return a.off < b.off; });]=])
    string(FIND "${_uc_hud_disc}" "${_uc_hud_table_anchor}" _uc_hud_first)
    string(FIND "${_uc_hud_disc}" "${_uc_hud_table_anchor}" _uc_hud_last REVERSE)
    if(_uc_hud_first LESS 0 OR NOT _uc_hud_first EQUAL _uc_hud_last)
        message(FATAL_ERROR "Unexpected WiiKit disc table anchor")
    endif()
    string(REPLACE "${_uc_hud_table_anchor}" [=[    std::sort(g_regions.begin(), g_regions.end(), [](const Region& a, const Region& b) { return a.off < b.off; });
    if (uc_pc_settings.hud_margin) {
        unsigned found=0;
        for (const auto& region:g_regions) {
            if (!uc_hud_path(region.path)) continue;
            ++found;
            rt_log("UC_HUD_LAYOUT disc candidate %s size=%llu",region.path.c_str(),(unsigned long long)region.size);
        }
        rt_log("UC_HUD_LAYOUT disc candidates=%u",found);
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
