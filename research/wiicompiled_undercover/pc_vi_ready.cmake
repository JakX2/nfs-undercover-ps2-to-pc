# Optional host-only scheduling policy plus read-only timeline measurements.
# Run after presentation, synchronization and compact EFB hooks.
function(_uc_vi_replace old new)
    string(FIND "${_uc_video}" "${old}" first)
    string(FIND "${_uc_video}" "${old}" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "VI ready-first anchor mismatch: ${old}")
    endif()
    string(REPLACE "${old}" "${new}" result "${_uc_video}")
    set(_uc_video "${result}" PARENT_SCOPE)
endfunction()
_uc_vi_replace([=[#include "pc_sync_stats.h"]=] [=[#include "pc_sync_stats.h"
#include "pc_vi_ready.h"]=])
_uc_vi_replace([=[uc_sync::Selection uc_vi_selection;]=] [=[uc_sync::Selection uc_vi_selection;
uc_vi::State uc_vi_state;
const bool uc_vi_ready_first=[] {const char* s=std::getenv("UC_VI_READY_FIRST");return s && std::strcmp(s,"1")==0;}();
uint64_t uc_vi_now() {return uint64_t(std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now().time_since_epoch()).count());}]=])
_uc_vi_replace([=[uint64_t uc_generation=0; };]=] [=[uint64_t uc_generation=0; uint64_t uc_copy_at=0; };]=])
_uc_vi_replace([=[        t.uc_generation=cnt.frames; // also used by optional SMAA intermediate cache]=] [=[        t.uc_generation=cnt.frames; // also used by optional SMAA intermediate cache
        if(uc_sync_active()) {t.uc_copy_at=uc_vi_now();uc_vi_state.copy(t.uc_copy_at);}]=])
_uc_vi_replace([=[    auto it = xfbs.find(xfb_addr.load());]=] [=[    const uint32_t uc_requested=xfb_addr.load();
    auto it = xfbs.find(uc_requested);]=])
_uc_vi_replace([=[        if(g_vperf_on && t.name && t.w>0 && t.h>0 && dw>0 && dh>0)
            uc_present_generation=t.uc_generation;]=] [=[        if((g_vperf_on || uc_vi_ready_first) && t.name && t.w>0 && t.h>0 && dw>0 && dh>0) {
            uc_present_generation=t.uc_generation;
            if(uc_sync_active() && t.uc_copy_at) uc_vi_state.selected(uc_vi_now()-t.uc_copy_at);
        }]=])
_uc_vi_replace([=[    const bool uc_swap_ok=SDL_GL_SwapWindow(win);]=] [=[    const bool uc_swap_ok=SDL_GL_SwapWindow(win);
    if(uc_vi_ready_first || uc_sync_active())
        uc_vi_state.swap(uc_swap_ok,uc_present_generation,cnt.frames,uc_requested,uc_sync_active());]=])
_uc_vi_replace([=[    q.push_back(Chunk{std::move(rec), frames});]=] [=[    q.push_back(Chunk{std::move(rec), frames});
    if(uc_sync_active()) q.back().uc_enqueued=Clock::now();]=])
_uc_vi_replace([=[                if (q.empty()) break;
                c = std::move(q.front());]=] [=[                if (q.empty()) break;
                // No FIFO changes: leave the head queued until the next iteration.
                // Only prioritize a valid, new, exact VI-requested XFB.
                if(uc_vi_ready_first && retraces.load()!=seen) {
                    const auto ready=xfbs.find(xfb_addr.load());
                    const bool found=ready!=xfbs.end() && ready->second.name && ready->second.w>0 && ready->second.h>0;
                    if(uc_vi_state.ready(true,true,found,found?ready->second.uc_generation:0)) {
                        if(uc_sync_active())uc_vi_state.defer(q.front().readback);
                        break;
                    }
                }
                c = std::move(q.front());]=])
_uc_vi_replace([=[                busy = true; continue;
            }
            auto te = Clock::now();]=] [=[                if(uc_sync_active() && retraces.load()!=seen) ++uc_vi_state.counts.readback_pending;
                busy = true; continue;
            }
            auto te = Clock::now();
            if(uc_sync_active() && c.uc_enqueued!=Clock::time_point{}) uc_vi_state.queue(uc_sync::elapsed(c.uc_enqueued,te));]=])
_uc_vi_replace([=[    warm_start();

    auto t0 = Clock::now(), t_title = t0;]=] [=[    if(uc_sync_active() || uc_vi_ready_first) rt_log("UC_VI_READY_FIRST enabled=%d",int(uc_vi_ready_first));
    warm_start();

    auto t0 = Clock::now(), t_title = t0;]=])
_uc_vi_replace([=[            frames_then = cnt.frames;]=] [=[            if(uc_sync_active()) {
                const auto v=uc_vi_state.take();
                rt_log("UC_VI_TIMELINE interval_ms=%.3f repeat_no_copy=%llu repeat_new_copy=%llu repeat_addr_changed=%llu early_normal=%llu early_readback=%llu readback_pending=%llu copies=%llu copy_gap_n=%llu copy_gap_ms=%.3f copy_gap_max_ms=%.3f copy_gap_over33=%llu queue_n=%llu queue_ms=%.3f queue_max_ms=%.3f selected_n=%llu selected_age_ms=%.3f selected_age_max_ms=%.3f",
                    1000.0*s,(unsigned long long)v.repeats_no_copy,(unsigned long long)v.repeats_new_copy,(unsigned long long)v.repeats_addr_changed,
                    (unsigned long long)v.early_normal,(unsigned long long)v.early_readback,(unsigned long long)v.readback_pending,
                    (unsigned long long)v.copies,(unsigned long long)v.copy_gap_n,v.copy_gap_ns/1e6,v.copy_gap_max_ns/1e6,(unsigned long long)v.copy_gap_over33,
                    (unsigned long long)v.queue_n,v.queue_ns/1e6,v.queue_max_ns/1e6,(unsigned long long)v.selected_n,v.selected_ns/1e6,v.selected_max_ns/1e6);
            }
            frames_then = cnt.frames;]=])
