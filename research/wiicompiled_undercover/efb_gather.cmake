# Opt-in GPU sampling at the exact native pixel coordinates, not filtered blits.
option(UC_EFB_GATHER "Build native-grid EFB gather" OFF)
if(UC_EFB_GATHER)
    function(_uc_efb_replace old new)
        string(FIND "${_uc_video}" "${old}" pos)
        if(pos LESS 0)
            message(FATAL_ERROR "EFB gather patch anchor missing: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" result "${_uc_video}")
        set(_uc_video "${result}" PARENT_SCOPE)
    endfunction()
    _uc_efb_replace([=[void efb_readback() {
    int W = EFB_W * S, H = EFB_H * S;]=] [=[#include "efb_gather.h"
void efb_readback() {
    static std::vector<uint32_t> gathered_color, gathered_depth;
    bool gathered=uc_efb_gather(gathered_color,gathered_depth);
    if(gathered && !uc_efb_verify) {
        std::lock_guard<std::mutex> lk(rb_mx);
        rb_argb->swap(gathered_color); rb_z->swap(gathered_depth);
        rb_ready=true; rb_cv.notify_all(); return;
    }
    int W = EFB_W * S, H = EFB_H * S;]=])
    _uc_efb_replace([=[    rb_ready = true;
    rb_cv.notify_all();
}

// An EFB copy to texture]=] [=[    if(gathered) {
        ++uc_efb_checks;
        if(*rb_argb!=gathered_color || *rb_z!=gathered_depth) {
            uc_efb_enabled=false;
            rt_log("UC_EFB_VERIFY mismatch check=%llu; using reference", (unsigned long long)uc_efb_checks);
        } else if(uc_efb_checks==1 || uc_efb_checks%100==0) {
            rt_log("UC_EFB_VERIFY matched=%llu", (unsigned long long)uc_efb_checks);
        }
    }
    rb_ready = true;
    rb_cv.notify_all();
}

// An EFB copy to texture]=])
    message(STATUS "UC_EFB_GATHER built; runtime opt-in, optional exact reference comparison")
endif()
