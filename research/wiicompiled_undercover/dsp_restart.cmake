# AX shutdown/reboot mailbox support for the pinned WiiKit runtime.
# Generate a build-local source copy; never edit the upstream checkout.
set(_uc_hw_original "${WIIKIT_RUNTIME}/hw.cpp")
file(SHA256 "${_uc_hw_original}" _uc_hw_sha)
if(NOT _uc_hw_sha STREQUAL "c21ced7c9df61a16df6f329b1faf0104ae01564ae722b1889666cfc8385d8675")
    message(FATAL_ERROR "Unexpected WiiKit hw.cpp identity; review AX restart patch")
endif()
file(READ "${_uc_hw_original}" _uc_hw_text)
set(_uc_hw_anchor [=[        } else if (m != 0xCDD10003) {]=])
set(_uc_hw_replacement [=[        } else if (m == 0xCDD10002u) {
            // AX task ended; the next task boots through the DSP ROM.
            // Retire old task mail before announcing the ROM, and discard
            // any unfinished command-list state. Preserve AI/ARAM flags.
            dsp_to_cpu.clear();
            dsp_cr &= ~DSP_DSPINT;
            dsp_cmdlist_next = false;
            dsp_ucode = Ucode::ROM;
            dsp_start();
            rt_log("UC_DSP_AX_RESTART rom_ready=1");
        } else if (m != 0xCDD10003) {]=])
string(FIND "${_uc_hw_text}" "${_uc_hw_anchor}" _uc_hw_position)
if(_uc_hw_position LESS 0)
    message(FATAL_ERROR "AX restart patch anchor missing")
endif()
string(REPLACE "${_uc_hw_anchor}" "${_uc_hw_replacement}" _uc_hw_text "${_uc_hw_text}")
set(_uc_hw_generated "${CMAKE_CURRENT_BINARY_DIR}/uc_hw_restart.cpp")
file(CONFIGURE OUTPUT "${_uc_hw_generated}" CONTENT "${_uc_hw_text}" @ONLY)
get_target_property(_uc_hw_sources wiikit_hw SOURCES)
if(NOT _uc_hw_original IN_LIST _uc_hw_sources)
    message(FATAL_ERROR "Unexpected pinned WiiKit hardware target layout")
endif()
list(REMOVE_ITEM _uc_hw_sources "${_uc_hw_original}")
set_property(TARGET wiikit_hw PROPERTY SOURCES "${_uc_hw_sources}")
target_sources(wiikit_hw PRIVATE "${_uc_hw_generated}")

add_executable(uc_dsp_restart_test EXCLUDE_FROM_ALL "${CMAKE_CURRENT_LIST_DIR}/dsp_restart_test.cpp")
target_link_libraries(uc_dsp_restart_test PRIVATE wiikit_core wiikit_hw recomp)
if(WIN32)
    target_link_libraries(uc_dsp_restart_test PRIVATE winmm)
endif()
