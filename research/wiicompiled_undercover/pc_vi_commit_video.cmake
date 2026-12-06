# Applied after the existing VI trace and scheduling hooks.
_uc_vi_replace([=[#include "pc_vi_trace.h"]=] [=[#include "pc_vi_trace.h"
#include "pc_vi_commit.h"
uc_vi_commit::Gate uc_vi_commit_gate;]=])
_uc_vi_replace([=[    uc_vi_trace_rec.retrace(retraces,xfb_addr);]=] [=[    uc_vi_trace_rec.retrace(retraces,xfb_addr);
    if(uc_vi_commit::enabled())uc_vi_commit::published.store(retraces.load());]=])
_uc_vi_replace([=[    uc_vi_trace_open();
    warm_start();]=] [=[    uc_vi_trace_open();
    if(uc_vi_commit::enabled()) {
        uc_vi_commit::wake_renderer.store(+[]{SDL_SignalSemaphore(wake);});
        rt_log("UC_VI_COMMIT_SYNC enabled=1 fallback_ms=3");
    }
    warm_start();]=])
_uc_vi_replace([=[if(uc_vi_ready_first && retraces.load()!=seen)]=] [=[if(!uc_vi_commit::enabled() && uc_vi_ready_first && retraces.load()!=seen)]=])
_uc_vi_replace([=[        uint32_t r = retraces.load();
        if (r != seen) {]=] [=[        uint32_t r = retraces.load();
        const bool uc_commit_on=uc_vi_commit::enabled();
        const auto uc_decision=uc_commit_on && r!=seen
            ?uc_vi_commit_gate.decide(r,seen,uc_vi_commit::committed.load(),uc_vi_now())
            :uc_vi_commit::Gate::Decision::none;
        const bool uc_deferred=uc_decision==uc_vi_commit::Gate::Decision::defer;
        if (r != seen && !uc_deferred) {
            if(uc_commit_on)uc_vi_commit_gate.consume(uc_decision,uc_vi_now());]=])
_uc_vi_replace([=[        if (!busy) SDL_WaitSemaphoreTimeout(wake, 5);]=] [=[        if (!busy) SDL_WaitSemaphoreTimeout(wake, uc_deferred?1:5);]=])
_uc_vi_replace([=[            uc_vi_trace_flush();
            frames_then = cnt.frames;]=] [=[            if(uc_sync_active() && uc_vi_commit::enabled()) {
                const auto c=uc_vi_commit_gate.take();
                rt_log("UC_VI_COMMIT_PERF committed=%llu timeout=%llu waited=%llu max_wait_ms=%.3f",
                    (unsigned long long)c.committed,(unsigned long long)c.timeouts,(unsigned long long)c.waited,c.max_wait_ns/1e6);
            }
            uc_vi_trace_flush();
            frames_then = cnt.frames;]=])
