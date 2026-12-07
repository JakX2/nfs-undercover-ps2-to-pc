# The existing GX mutex and rec_total snapshot invalidation remain unchanged.
function(_uc_compact_gx_replace old new)
    string(FIND "${_uc_gx}" "${old}" first)
    string(FIND "${_uc_gx}" "${old}" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "Compact EFB GX anchor mismatch: ${old}")
    endif()
    string(REPLACE "${old}" "${new}" result "${_uc_gx}")
    set(_uc_gx "${result}" PARENT_SCOPE)
endfunction()
_uc_compact_gx_replace([=[#include "pc_sync_stats.h"]=] [=[#include "pc_sync_stats.h"
#include "pc_efb_slice.h"]=])
_uc_compact_gx_replace([=[    static std::vector<uint32_t> argb, z;
    static uint64_t at = UINT64_MAX;]=] [=[    static std::vector<uint32_t> argb, z;
    static uc_efb::Slice uc_slice;
    static uint64_t at = UINT64_MAX;]=])
_uc_compact_gx_replace([=[        if (!video_efb_read(argb, z)) return 0;]=] [=[        if (!uc_video_efb_hint(argb,z,a,uc_slice)) return 0;]=])
_uc_compact_gx_replace([=[    return (a & 0x400000u ? z : argb)[y * 640 + x];]=] [=[    if(!uc_slice.contains(x,y)) {
        if(!uc_video_efb_expand(argb,z,uc_slice)) rt_die("UC_EFB_COMPACT expansion unavailable");
    }
    return (a & 0x400000u ? z : argb)[uc_slice.index(x,y)];]=])
