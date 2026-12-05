# Read-only first-failure context, applied after the other GX transformations.
option(UC_GX_DESYNC_TRACE "Build opt-in GX stream failure diagnostics" OFF)
if(UC_GX_DESYNC_TRACE)
    function(_uc_desync_replace old new)
        string(FIND "${_uc_gx}" "${old}" first)
        string(FIND "${_uc_gx}" "${old}" last REVERSE)
        if(first LESS 0 OR NOT first EQUAL last)
            message(FATAL_ERROR "GX desync trace anchor mismatch: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" result "${_uc_gx}")
        set(_uc_gx "${result}" PARENT_SCOPE)
    endfunction()
    _uc_desync_replace([=[// parse one command at p (n bytes available); returns its length, 0 if incomplete
size_t parse(const uint8_t* p, size_t n, bool in_dl);]=] [=[// Diagnostic offsets are logical bytes consumed, not guessed FIFO addresses.
const bool uc_desync_trace = [] { const char* s = std::getenv("UC_GX_DESYNC_TRACE"); return s && std::strcmp(s,"1")==0; }();
struct UcGxLocation {
    uint32_t dl_addr=0;
    uint64_t offset=0, previous_offset=0;
    size_t previous_len=0;
    unsigned previous_op=0;
    void consumed(unsigned op, size_t len) {
        previous_op=op; previous_len=len; previous_offset=offset; offset+=len;
    }
};
UcGxLocation uc_fifo_location;
// parse one command at p (n bytes available); returns its length, 0 if incomplete
size_t parse(const uint8_t* p, size_t n, bool in_dl, const UcGxLocation* loc);]=])
    _uc_desync_replace([=[    const uint8_t* p = host(virt(addr));
    size_t off = 0;
    while (off < size) {]=] [=[    const uint8_t* p = host(virt(addr));
    size_t off = 0;
    UcGxLocation loc;
    loc.dl_addr=addr;
    while (off < size) {]=])
    _uc_desync_replace([=[        size_t k = parse(p + off, size - off, true);
        if (!k) break;
        off += k;]=] [=[        if (uc_desync_trace) loc.offset=off;
        size_t k = parse(p + off, size - off, true, uc_desync_trace?&loc:nullptr);
        if (!k) break;
        if (uc_desync_trace) loc.consumed(p[off],k);
        off += k;]=])
    _uc_desync_replace([=[size_t parse(const uint8_t* p, size_t n, bool in_dl) {]=] [=[size_t parse(const uint8_t* p, size_t n, bool in_dl, const UcGxLocation* loc) {]=])
    _uc_desync_replace([=[    if (!desync) rt_log("gx: unknown command %02X: the stream is lost from here", op);]=] [=[    if (!desync && loc) {
        rt_log("UC_GX_DESYNC source=%s op=%02X dl=%08X offset=%llu remaining=%llu prev_op=%02X prev_offset=%llu prev_len=%llu",
            in_dl?"dl":"fifo",unsigned(op),unsigned(loc->dl_addr),
            (unsigned long long)loc->offset,(unsigned long long)n,loc->previous_op,
            (unsigned long long)loc->previous_offset,(unsigned long long)loc->previous_len);
        rt_log("UC_GX_DESYNC_STATE base=%08X end=%08X wptr=%08X control=%04X held=%llu frame=%llu lr=%08X vcd_lo=%08X vcd_hi=%08X",
            unsigned(pi_base),unsigned(pi_end),unsigned(pi_wptr),unsigned(cp_reg16[1]),
            (unsigned long long)held.size(),(unsigned long long)st.frames,t_ppc?unsigned(t_ppc->lr):0u,
            unsigned(cp[0x50]),unsigned(cp[0x60]));
    }
    if (!desync) rt_log("gx: unknown command %02X: the stream is lost from here", op);]=])
    _uc_desync_replace([=[        size_t k = parse(stream.data() + off, stream.size() - off, false);
        if (!k) { --st.cmds; break; }
        off += k;]=] [=[        size_t k = parse(stream.data() + off, stream.size() - off, false, uc_desync_trace?&uc_fifo_location:nullptr);
        if (!k) { --st.cmds; break; }
        if (uc_desync_trace) uc_fifo_location.consumed(stream[off],k);
        off += k;]=])
    message(STATUS "UC_GX_DESYNC_TRACE built; runtime opt-in, no parser policy changes")
endif()
