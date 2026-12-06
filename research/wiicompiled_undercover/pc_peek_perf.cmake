# Profile completed snapshot accesses, never change the cached EFB data.
function(_uc_peek_replace old new)
    string(FIND "${_uc_gx}" "${old}" first)
    string(FIND "${_uc_gx}" "${old}" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "EFB peek profile anchor mismatch: ${old}")
    endif()
    string(REPLACE "${old}" "${new}" result "${_uc_gx}")
    set(_uc_gx "${result}" PARENT_SCOPE)
endfunction()
_uc_peek_replace([=[#include "video.h"]=] [=[#include "video.h"
#include "pc_sync_stats.h"]=])
_uc_peek_replace([=[    ++st.peeks;
    if (at != rec_total) {]=] [=[    ++st.peeks;
    static const bool uc_profile=[] { const char* s=std::getenv("UC_SYNC_PROFILE"); return s && std::strcmp(s,"1")==0; }();
    static uc_sync::PeekStats uc_peeks;
    const bool uc_active=uc_profile && g_vperf_on;
    if (at != rec_total) {]=])
_uc_peek_replace([=[        at = rec_total;
    }
    uint32_t x = a >> 2 & 0x3FF, y = a >> 12 & 0x3FF;]=] [=[        at = rec_total;
        if(uc_active) {
            uc_peeks.begin();
            if(uc_peeks.totals.snapshots>=120) {
                auto s=uc_peeks.take();
                rt_log("UC_EFB_PEEKS snapshots=%llu depth=%llu color=%llu invalid=%llu depth_only=%llu small8x8=%llu max_peeks=%llu max_area=%llu",
                    (unsigned long long)s.snapshots,(unsigned long long)s.depth,(unsigned long long)s.color,
                    (unsigned long long)s.invalid,(unsigned long long)s.depth_only,(unsigned long long)s.small,
                    (unsigned long long)s.max_peeks,(unsigned long long)s.max_area);
            }
        }
    }
    uint32_t x = a >> 2 & 0x3FF, y = a >> 12 & 0x3FF;
    if(uc_active) uc_peeks.sample(x,y,(a & 0x400000u)!=0);]=])
