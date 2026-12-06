# Requires the existing native-grid gather and GX fastpath. Run after sync profiling.
function(_uc_compact_replace old new)
    string(FIND "${_uc_video}" "${old}" first)
    string(FIND "${_uc_video}" "${old}" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "Compact EFB renderer anchor mismatch: ${old}")
    endif()
    string(REPLACE "${old}" "${new}" result "${_uc_video}")
    set(_uc_video "${result}" PARENT_SCOPE)
endfunction()
_uc_compact_replace([=[#include "pc_sync_stats.h"]=] [=[#include "pc_sync_stats.h"
#include "pc_efb_slice.h"]=])
_uc_compact_replace([=[Clock::time_point uc_enqueued{}; };]=] [=[Clock::time_point uc_enqueued{};
    uc_efb::Slice* uc_slice=nullptr; uint32_t uc_hint=0; bool uc_expand=false; };]=])
_uc_compact_replace([=[#include "efb_gather.h"
void efb_readback() {]=] [=[#include "efb_gather.h"
#include "pc_efb_compact.h"
void efb_readback(uc_efb::Slice* slice,uint32_t hint,bool expand) {
    if(expand) { uc_compact_expand(slice); return; }
    if(uc_compact_requested) {
        uc_compact_new_generation();
        if(uc_compact_capture(slice,hint)) return;
    }]=])
_uc_compact_replace([=[bool video_efb_read(std::vector<uint32_t>& argb, std::vector<uint32_t>& z) {]=] [=[static bool uc_video_efb_request(std::vector<uint32_t>& argb, std::vector<uint32_t>& z,
                                 uint32_t hint,uc_efb::Slice* slice,bool expand) {]=])
_uc_compact_replace([=[    rb_z = &z;
    rb_ready = false;]=] [=[    rb_z = &z;
    rb_ready = false;
    if(slice && !expand) *slice={};]=])
_uc_compact_replace([=[        q.push_back(Chunk{{}, 0, true});]=] [=[        q.push_back(Chunk{{}, 0, true});
        q.back().uc_slice=slice; q.back().uc_hint=hint; q.back().uc_expand=expand;]=])
_uc_compact_replace([=[bool video_copy_read(]=] [=[bool video_efb_read(std::vector<uint32_t>& argb,std::vector<uint32_t>& z) {
    return uc_video_efb_request(argb,z,0,nullptr,false);
}
bool uc_video_efb_hint(std::vector<uint32_t>& argb,std::vector<uint32_t>& z,uint32_t hint,uc_efb::Slice& slice) {
    return uc_video_efb_request(argb,z,hint,&slice,false);
}
bool uc_video_efb_expand(std::vector<uint32_t>& argb,std::vector<uint32_t>& z,uc_efb::Slice& slice) {
    return uc_video_efb_request(argb,z,0,&slice,true);
}
bool video_copy_read(]=])
_uc_compact_replace([=[if (c.copy) copy_readback(c.copy); else efb_readback();]=] [=[if (c.copy) copy_readback(c.copy); else efb_readback(c.uc_slice,c.uc_hint,c.uc_expand);]=])
