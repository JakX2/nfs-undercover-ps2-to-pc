# Read-only diagnostics, enabled by WIIKIT_PERF and UC_SYNC_PROFILE=1.
# Run after pc_present_perf.cmake (XFB generation field available).
function(_uc_sync_replace old new)
    string(FIND "${_uc_video}" "${old}" first)
    string(FIND "${_uc_video}" "${old}" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "Synchronization profile anchor mismatch: ${old}")
    endif()
    string(REPLACE "${old}" "${new}" result "${_uc_video}")
    set(_uc_video "${result}" PARENT_SCOPE)
endfunction()
_uc_sync_replace([=[#include "pc_present_stats.h"]=] [=[#include "pc_present_stats.h"
#include "pc_sync_stats.h"]=])
_uc_sync_replace([=[using Clock = std::chrono::steady_clock;]=] [=[using Clock = std::chrono::steady_clock;
const bool uc_sync_profile=[] { const char* s=std::getenv("UC_SYNC_PROFILE"); return s && std::strcmp(s,"1")==0; }();
bool uc_sync_active() { return uc_sync_profile && g_vperf_on; }
uc_sync::SharedDuration uc_efb_producer;
uc_sync::Duration uc_efb_queue, uc_efb_gpu, uc_efb_convert;
uc_sync::Selection uc_vi_selection;]=])
_uc_sync_replace([=[bool readback = false; uint32_t copy = 0; };]=] [=[bool readback = false; uint32_t copy = 0; Clock::time_point uc_enqueued{}; };]=])
_uc_sync_replace([=[bool video_efb_read(std::vector<uint32_t>& argb, std::vector<uint32_t>& z) {
    if (!opt.enabled) return false;]=] [=[bool video_efb_read(std::vector<uint32_t>& argb, std::vector<uint32_t>& z) {
    if (!opt.enabled) return false;
    const auto uc_wait_start=uc_sync_active()?Clock::now():Clock::time_point{};]=])
_uc_sync_replace([=[        q.push_back(Chunk{{}, 0, true});]=] [=[        q.push_back(Chunk{{}, 0, true});
        if(uc_sync_active()) q.back().uc_enqueued=Clock::now();]=])
_uc_sync_replace([=[    return true;
}

bool video_copy_read(]=] [=[    if(uc_sync_active()) uc_efb_producer.add(uc_sync::elapsed(uc_wait_start));
    return true;
}

bool video_copy_read(]=])
_uc_sync_replace([=[                auto tr = Clock::now();
                if (c.copy) copy_readback(c.copy); else efb_readback();]=] [=[                auto tr = Clock::now();
                if(uc_sync_active() && !c.copy && c.uc_enqueued!=Clock::time_point{})
                    uc_efb_queue.add(uc_sync::elapsed(c.uc_enqueued,tr));
                if (c.copy) copy_readback(c.copy); else efb_readback();]=])
_uc_sync_replace([=[    auto it = xfbs.find(xfb_addr.load());
    if (it == xfbs.end()) it = xfbs.find(last_xfb);]=] [=[    auto it = xfbs.find(xfb_addr.load());
    const bool uc_requested_missing=it==xfbs.end();
    if (it == xfbs.end()) it = xfbs.find(last_xfb);
    if(uc_sync_active()) {
        const bool found=it!=xfbs.end();
        uc_vi_selection.record(found,uc_requested_missing && found,found?it->second.uc_generation:0,cnt.frames);
    }]=])
_uc_sync_replace([=[        if (r != seen) {
            seen = r;]=] [=[        if (r != seen) {
            if(uc_sync_active()) uc_vi_selection.retrace(seen,r);
            seen = r;]=])
_uc_sync_replace([=[    setup();
    warm_start();]=] [=[    setup();
    if(uc_sync_active()) rt_log("UC_SYNC_CONFIG frames_ahead=%d scale=%d",opt.frames_ahead,S);
    warm_start();]=])
_uc_sync_replace([=[            frames_then = cnt.frames;]=] [=[            if(uc_sync_active()) {
                const auto p=uc_efb_producer.take(), q=uc_efb_queue.take(), g=uc_efb_gpu.take(), c=uc_efb_convert.take();
                const auto v=uc_vi_selection.take();
                rt_log("UC_SYNC_PERF interval_ms=%.3f producer_n=%llu producer_ms=%.3f producer_max_ms=%.3f queue_n=%llu queue_ms=%.3f queue_max_ms=%.3f gather_n=%llu gather_gpu_ms=%.3f convert_n=%llu gather_convert_ms=%.3f",
                    1000.0*s,(unsigned long long)p.count,p.ms(),p.max_ms(),(unsigned long long)q.count,q.ms(),q.max_ms(),
                    (unsigned long long)g.count,g.ms(),(unsigned long long)c.count,c.ms());
                rt_log("UC_VI_PERF attempts=%llu fallback=%llu missing=%llu older=%llu coalesced=%llu",
                    (unsigned long long)v.attempts,(unsigned long long)v.fallback,(unsigned long long)v.missing,
                    (unsigned long long)v.older,(unsigned long long)v.coalesced);
            }
            frames_then = cnt.frames;]=])
