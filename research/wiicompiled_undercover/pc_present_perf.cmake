# Reporting only; no extra GL synchronization or change to frame pacing.
function(_uc_present_replace old new)
    string(FIND "${_uc_video}" "${old}" first)
    string(FIND "${_uc_video}" "${old}" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "Presentation statistics anchor mismatch: ${old}")
    endif()
    string(REPLACE "${old}" "${new}" result "${_uc_video}")
    set(_uc_video "${result}" PARENT_SCOPE)
endfunction()
_uc_present_replace([=[#include "renderer_shader_key.h"]=] [=[#include "renderer_shader_key.h"
#include "pc_present_stats.h"
#include "pc_frame_pacing.h"]=])
_uc_present_replace([=[struct Tex { GLuint name = 0; int w = 0, h = 0, levels = 0; };]=] [=[struct Tex { GLuint name = 0; int w = 0, h = 0, levels = 0; uint64_t uc_generation=0; };
UcPresentStats uc_present_stats;
uc_pacing::Stats uc_pacing_stats;]=])
_uc_present_replace([=[        ++cnt.frames;]=] [=[        ++cnt.frames;
        t.uc_generation=cnt.frames; // also used by optional SMAA intermediate cache]=])
_uc_present_replace([=[    ++cnt.presents;]=] [=[    ++cnt.presents;
    uint64_t uc_present_generation=0;]=])
_uc_present_replace([=[        int dw = (int)std::lround(r.w), dh = (int)std::lround(r.h);]=] [=[        int dw = (int)std::lround(r.w), dh = (int)std::lround(r.h);
        if(g_vperf_on && t.name && t.w>0 && t.h>0 && dw>0 && dh>0)
            uc_present_generation=t.uc_generation;]=])
_uc_present_replace([=[    SDL_GL_SwapWindow(win);]=] [=[    const auto uc_swap_start=g_vperf_on?std::chrono::steady_clock::now():std::chrono::steady_clock::time_point{};
    const bool uc_swap_ok=SDL_GL_SwapWindow(win);
    if(g_vperf_on) {
        const auto uc_swap_end=std::chrono::steady_clock::now();
        const auto ns=[](auto t){return uint64_t(std::chrono::duration_cast<std::chrono::nanoseconds>(t.time_since_epoch()).count());};
        uc_present_stats.record(uc_swap_ok,uc_present_generation);
        uc_pacing_stats.record(uc_swap_ok,uc_present_generation,ns(uc_swap_start),ns(uc_swap_end));
    }]=])
_uc_present_replace([=[            frames_then = cnt.frames;]=] [=[            if(g_vperf_on) {
                const auto p=uc_present_stats.take();
                rt_log("UC_PRESENT_PERF interval_ms=%.3f xfb_copies=%llu swaps=%llu changed=%llu repeats=%llu empty=%llu failed=%llu",
                    1000.0*s,(unsigned long long)(cnt.frames-frames_then),
                    (unsigned long long)p.swaps,(unsigned long long)p.changed,(unsigned long long)p.repeats,
                    (unsigned long long)p.empty,(unsigned long long)p.failed);
                const auto timing=uc_pacing_stats.take();
                const auto& call=timing.swap_call;const auto& gap=timing.swap_gap;const auto& fresh=timing.changed_gap;
                rt_log("UC_PACING_PERF interval_ms=%.3f call_n=%llu call_mean_ms=%.3f call_max_ms=%.3f gap_n=%llu gap_mean_ms=%.3f gap_max_ms=%.3f gap_over20=%llu gap_over33=%llu gap_over50=%llu changed_n=%llu changed_mean_ms=%.3f changed_max_ms=%.3f changed_over20=%llu changed_over33=%llu changed_over50=%llu",
                    1000.0*s,(unsigned long long)call.count,call.mean_ms(),call.max_ms(),
                    (unsigned long long)gap.count,gap.mean_ms(),gap.max_ms(),(unsigned long long)gap.over20,(unsigned long long)gap.over33,(unsigned long long)gap.over50,
                    (unsigned long long)fresh.count,fresh.mean_ms(),fresh.max_ms(),(unsigned long long)fresh.over20,(unsigned long long)fresh.over33,(unsigned long long)fresh.over50);
            }
            frames_then = cnt.frames;]=])
# SMAA is compiled only for the PC host. Counters do not wait for the GPU.
if(UC_PC_HOST)
    _uc_present_replace([=[            frames_then = cnt.frames;]=] [=[            if(g_vperf_on && uc_smaa_ready) {
                const auto aa=uc_smaa_cache.take();
                rt_log("UC_SMAA_PERF interval_ms=%.3f full=%llu reused=%llu enabled=%d",
                    1000.0*s,(unsigned long long)aa.full,(unsigned long long)aa.reused,int(uc_smaa_reuse_enabled));
            }
            frames_then = cnt.frames;]=])
endif()
