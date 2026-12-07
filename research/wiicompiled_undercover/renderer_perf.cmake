# Optional, pinned renderer changes; preserve the reference configuration.
option(UC_RENDERER_PERF "Allocation-free shader lookup and extended readback profiling" OFF)
option(UC_PC_VI_COMMIT_SYNC "Build experimental VI guest commit synchronization" OFF)
if(UC_RENDERER_PERF)
    set(_uc_video_original "${WIIKIT_RUNTIME}/video.cpp")
    file(SHA256 "${_uc_video_original}" _uc_video_sha)
    if(NOT _uc_video_sha STREQUAL "ccd0efea9b1cd75cfba5bb506ecc664ffa0d7e8ec0467ec2002de10477aaa905")
        message(FATAL_ERROR "Unexpected WiiKit video.cpp identity; review renderer patch")
    endif()
    file(READ "${_uc_video_original}" _uc_video)
    string(REPLACE [=[#include "video.h"]=] [=[#include "video.h"
#include "renderer_shader_key.h"]=] _uc_video "${_uc_video}")
    string(REPLACE [=[std::unordered_map<std::string, GLuint> programs;]=] [=[std::unordered_map<std::string, GLuint, UcShaderKeyHash, std::equal_to<>> programs;]=] _uc_video "${_uc_video}")
    string(REPLACE [=[    std::string key = gx_shader_key(bp, xf, vflags);]=] [=[    const UcShaderKey key_storage(bp, xf, vflags);
    const std::string_view key = key_storage.view();]=] _uc_video "${_uc_video}")
    string(REPLACE [=[programs.emplace(std::move(key),]=] [=[programs.emplace(std::string(key),]=] _uc_video "${_uc_video}")
    # The renderer already times record execution and presentation. Readbacks
    # run outside those scopes: measure them separately, including GPU waits.
    string(REPLACE [=[bool dump_ps = false;]=] [=[uint64_t uc_readback_ns = 0, uc_readback_count = 0, uc_copy_ns = 0, uc_copy_count = 0;
bool dump_ps = false;]=] _uc_video "${_uc_video}")
    string(REPLACE [=[            if (c.readback) { if (c.copy) copy_readback(c.copy); else efb_readback(); busy = true; continue; }]=] [=[            if (c.readback) {
                auto tr = Clock::now();
                if (c.copy) copy_readback(c.copy); else efb_readback();
                if (g_vperf_on) {
                    auto ns = (uint64_t)std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now() - tr).count();
                    if (c.copy) { uc_copy_ns += ns; ++uc_copy_count; }
                    else { uc_readback_ns += ns; ++uc_readback_count; }
                }
                busy = true; continue;
            }]=] _uc_video "${_uc_video}")
    string(REPLACE [=[            frames_then = cnt.frames;]=] [=[            if (g_vperf_on) {
                rt_log("UC_RENDER_PERF frames=%llu interval_ms=%.3f efb_count=%llu efb_ms=%.3f copy_count=%llu copy_ms=%.3f",
                       (unsigned long long)(cnt.frames - frames_then), 1000.0 * s,
                       (unsigned long long)uc_readback_count, uc_readback_ns / 1e6,
                       (unsigned long long)uc_copy_count, uc_copy_ns / 1e6);
                uc_readback_ns = uc_readback_count = uc_copy_ns = uc_copy_count = 0;
            }
            frames_then = cnt.frames;]=] _uc_video "${_uc_video}")
    include("${CMAKE_CURRENT_LIST_DIR}/efb_gather.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/gl_draw_state.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_host.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_anisotropy.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_texture_filtering.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_fxaa.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_smaa.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_windows_branding.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_texture_capture.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_control_override.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_present_perf.cmake")
    if(UC_PC_PAD_PANEL AND UC_PC_CONTROL_OVERRIDE)
        include("${CMAKE_CURRENT_LIST_DIR}/pc_pad_panel_zoom.cmake")
    endif()
    include("${CMAKE_CURRENT_LIST_DIR}/pc_sync_perf.cmake")
    if(UC_EFB_GATHER AND UC_GX_FASTPATH)
        include("${CMAKE_CURRENT_LIST_DIR}/pc_efb_compact_video.cmake")
        message(STATUS "UC_EFB_COMPACT: built, runtime opt-in")
    endif()
    include("${CMAKE_CURRENT_LIST_DIR}/pc_vi_ready.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_vi_trace.cmake")
    if(UC_PC_VI_COMMIT_SYNC)
        include("${CMAKE_CURRENT_LIST_DIR}/pc_vi_commit_video.cmake")
    endif()
    # WiiKit terminates from the renderer with _Exit, bypassing LLVM's
    # atexit profile writer. Keep the existing shutdown semantics; explicitly
    # dump only in a training build. Keep the call site in both PGO modes
    # and exclude the cold helper from instrumentation.
    if(UC_PC_PGO STREQUAL "train" OR UC_PC_PGO STREQUAL "use")
        string(FIND "${_uc_video}" "std::_Exit(0);" _uc_pgo_exit)
        if(_uc_pgo_exit EQUAL -1)
            message(FATAL_ERROR "PGO renderer shutdown anchor missing")
        endif()
        string(REPLACE [=[std::_Exit(0);]=] [=[uc_pgo_flush_before_exit();
            std::_Exit(0);]=] _uc_video "${_uc_video}")
        string(PREPEND _uc_video [=[#include <cstdio>
#if defined(UC_PGO_TRAIN)
extern "C" int __llvm_profile_dump(void);
#endif
static __attribute__((no_profile_instrument_function,noinline)) void uc_pgo_flush_before_exit() noexcept {
#if defined(UC_PGO_TRAIN)
    const int status = __llvm_profile_dump();
    std::fprintf(stderr, "UC_PGO_FLUSH status=%d\n", status);
    std::fflush(stderr);
#endif
}
]=])
        if(UC_PC_PGO STREQUAL "train")
            target_compile_definitions(wiikit_hw PRIVATE UC_PGO_TRAIN=1)
        endif()
        message(STATUS "UC_PC_PGO: explicit renderer shutdown flush (train only)")
    endif()
    set(_uc_video_generated "${CMAKE_CURRENT_BINARY_DIR}/uc_video_perf.cpp")
    file(CONFIGURE OUTPUT "${_uc_video_generated}" CONTENT "${_uc_video}" @ONLY)
    get_target_property(_uc_video_sources wiikit_hw SOURCES)
    if(NOT _uc_video_original IN_LIST _uc_video_sources)
        message(FATAL_ERROR "Unexpected WiiKit video source layout")
    endif()
    list(REMOVE_ITEM _uc_video_sources "${_uc_video_original}")
    set_property(TARGET wiikit_hw PROPERTY SOURCES "${_uc_video_sources}")
    target_sources(wiikit_hw PRIVATE "${_uc_video_generated}")
    target_include_directories(wiikit_hw PRIVATE "${CMAKE_CURRENT_LIST_DIR}")
    message(STATUS "UC_RENDERER_PERF: enabled (same shaders, extended timing)")
endif()
