# Undercover-specific SDK ABI selection for the real WiiKit host executable.
target_sources(wiiboot PRIVATE "${CMAKE_CURRENT_LIST_DIR}/undercover_layer.cpp")
option(UC_AEMS_CAPTURE "Enable optional owner-private relocated audio-bank capture" OFF)
set(UC_AEMS_NATIVE_DIR "" CACHE PATH "Private generated AEMS native code directory")
if(UC_AEMS_CAPTURE)
    target_sources(wiiboot PRIVATE "${CMAKE_CURRENT_LIST_DIR}/aems_capture.cpp")
endif()
if(UC_AEMS_NATIVE_DIR)
    foreach(name core_aems.cpp aems_native.cpp)
        if(NOT EXISTS "${UC_AEMS_NATIVE_DIR}/${name}")
            message(FATAL_ERROR "Missing owner-generated AEMS source")
        endif()
    endforeach()
    get_target_property(core_sources wiikit_core SOURCES)
    set(original_core "${WIIKIT_RUNTIME}/core.cpp")
    if(NOT original_core IN_LIST core_sources)
        message(FATAL_ERROR "Unexpected pinned WiiKit core source layout")
    endif()
    list(REMOVE_ITEM core_sources "${original_core}")
    set_property(TARGET wiikit_core PROPERTY SOURCES "${core_sources}")
    target_sources(wiikit_core PRIVATE "${UC_AEMS_NATIVE_DIR}/core_aems.cpp" "${UC_AEMS_NATIVE_DIR}/aems_native.cpp")
endif()

include("${CMAKE_CURRENT_LIST_DIR}/dsp_restart.cmake")

option(UC_PC_MW_PRESET "Build experimental context-aware Xbox/PS4 presets" OFF)
if(UC_PC_MW_PRESET AND NOT UC_PC_HOST)
    message(FATAL_ERROR "MW preset requires UC_PC_HOST=ON")
endif()
option(UC_PC_PAD_PANEL "Build experimental baked Xbox/PS4 controls panel" OFF)
include("${CMAKE_CURRENT_LIST_DIR}/renderer_perf.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/gx_fastpath.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_control_text.cmake")
include("${CMAKE_CURRENT_LIST_DIR}/pc_autosave_cleanup.cmake")
if(UC_PC_PAD_PANEL AND (NOT UC_PC_CONTROL_TEXT OR NOT UC_PC_CONTROL_OVERRIDE OR NOT UC_PC_MW_PRESET OR NOT UC_RENDERER_PERF))
    message(FATAL_ERROR "Pad panel requires control text, control override, MW preset and renderer perf options")
endif()

include("${CMAKE_CURRENT_LIST_DIR}/pc_title_cleanup.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_effects.cmake")
include("${CMAKE_CURRENT_LIST_DIR}/pc_speedbreaker.cmake")
include("${CMAKE_CURRENT_LIST_DIR}/pc_hud_layout.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_car_lod.cmake")
include("${CMAKE_CURRENT_LIST_DIR}/pc_debug_customize.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_eatrax_trace.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_scenery_distance.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_traffic_spawn.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_vignette.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_vi_commit_guest.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_psa_skip.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_input_trace.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_visibility_trace.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_disc_cache.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_lto.cmake")

include("${CMAKE_CURRENT_LIST_DIR}/pc_pgo.cmake")
