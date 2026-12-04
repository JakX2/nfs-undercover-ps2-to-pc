# Independent runtime switches for reducing pure state records and bulk FIFO stores.
option(UC_GX_RECORDS "Build GX record and FIFO fast paths" OFF)
if(UC_GX_RECORDS)
    function(_uc_records_replace old new)
        string(FIND "${_uc_gx}" "${old}" pos)
        if(pos LESS 0)
            message(FATAL_ERROR "GX record patch anchor missing: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" result "${_uc_gx}")
        set(_uc_gx "${result}" PARENT_SCOPE)
    endfunction()
    _uc_records_replace([=[#include "gxtex.h"]=] [=[#include "gxtex.h"
#include "gx_records.h"]=])
    _uc_records_replace([=[// ---- BP ----------------------------------------------------------------------------------------]=] [=[const bool uc_records_on = [] { const char* s = std::getenv("UC_GX_RECORDS"); return s && std::strcmp(s,"1")==0; }();
const bool uc_fifo_on = [] { const char* s = std::getenv("UC_GX_FIFO_BULK"); return s && std::strcmp(s,"1")==0; }();
const bool uc_records_profile = [] { const char* s = std::getenv("UC_GX_RECORD_PROFILE"); return s && std::strcmp(s,"1")==0; }();
UcGxRecordState uc_record_state;
std::atomic<uint64_t> uc_bp_checks{0}, uc_bp_skips{0}, uc_xf_checks{0}, uc_xf_skips{0}, uc_fifo_bulk{0}, uc_fifo_scalar{0};
// ---- BP ----------------------------------------------------------------------------------------]=])
    _uc_records_replace([=[    if (video) {
        put<uint8_t>(VC_BP);]=] [=[    bool emit_bp = video;
    if (video && uc_records_on) {
        emit_bp = uc_record_state.bp_needed(reg,bp[reg]);
        if (uc_records_profile) {
            uc_bp_checks.fetch_add(1,std::memory_order_relaxed);
            if (!emit_bp) uc_bp_skips.fetch_add(1,std::memory_order_relaxed);
        }
    }
    if (emit_bp) {
        put<uint8_t>(VC_BP);]=])
    _uc_records_replace([=[    if (video) {
        put<uint8_t>(VC_XF);]=] [=[    bool emit_xf = video;
    if (video && uc_records_on) {
        emit_xf = uc_record_state.xf_needed(addr,n,&xf[addr]);
        if (uc_records_profile) {
            uc_xf_checks.fetch_add(1,std::memory_order_relaxed);
            if (!emit_xf) uc_xf_skips.fetch_add(1,std::memory_order_relaxed);
        }
    }
    if (emit_xf) {
        put<uint8_t>(VC_XF);]=])
    _uc_records_replace([=[    uint32_t at = pi_wptr_addr();
    for (int i = 0; i < n; ++i) {]=] [=[    uint32_t at = pi_wptr_addr();
    if (uc_fifo_on && uc_fifo_contiguous(pi_wptr,pi_end,n)) {
        std::memcpy(host(virt(at)),b,32);
        pi_wptr = uc_fifo_advance(pi_wptr,pi_base,pi_end);
        if (uc_records_profile) uc_fifo_bulk.fetch_add(1,std::memory_order_relaxed);
    } else {
    if (uc_records_profile) uc_fifo_scalar.fetch_add(1,std::memory_order_relaxed);
    for (int i = 0; i < n; ++i) {]=])
    _uc_records_replace([=[    if (!linked()) return;
    if (held.empty()]=] [=[    }
    if (!linked()) return;
    if (held.empty()]=])
    _uc_records_replace([=[void gx_report() {]=] [=[void gx_report() {
    if (uc_records_profile) {
        rt_log("UC_GX_RECORDS bp_checks=%llu bp_skips=%llu xf_checks=%llu xf_skips=%llu fifo_bulk=%llu fifo_scalar=%llu",
            (unsigned long long)uc_bp_checks.load(std::memory_order_relaxed),
            (unsigned long long)uc_bp_skips.load(std::memory_order_relaxed),
            (unsigned long long)uc_xf_checks.load(std::memory_order_relaxed),
            (unsigned long long)uc_xf_skips.load(std::memory_order_relaxed),
            (unsigned long long)uc_fifo_bulk.load(std::memory_order_relaxed),
            (unsigned long long)uc_fifo_scalar.load(std::memory_order_relaxed));
    }]=])
    target_include_directories(wiikit_hw PRIVATE "${CMAKE_CURRENT_LIST_DIR}")
    message(STATUS "UC_GX_RECORDS built; separate runtime opt-ins for state and FIFO")
endif()
