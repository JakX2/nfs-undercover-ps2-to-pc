# Preserve every real GX command and original command counts.
option(UC_GX_PARSER_CACHE "Build opt-in GX parser fast paths" OFF)
if(UC_GX_PARSER_CACHE)
    function(_uc_parser_replace old new)
        string(FIND "${_uc_gx}" "${old}" pos)
        if(pos LESS 0)
            message(FATAL_ERROR "GX parser patch anchor missing: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" result "${_uc_gx}")
        set(_uc_gx "${result}" PARENT_SCOPE)
    endfunction()
    _uc_parser_replace([=[// an attribute's data: in the stream (direct) or in its array (indexed)]=] [=[const bool uc_parser_on = [] { const char* s = std::getenv("UC_GX_PARSER_CACHE"); return s && std::strcmp(s,"1")==0; }();
const bool uc_parser_profile = [] { const char* s = std::getenv("UC_GX_PARSER_PROFILE"); return s && std::strcmp(s,"1")==0; }();
struct UcParserStats { std::atomic<uint64_t> format_hits{0}, format_misses{0}, padding{0}, runs{0}; } uc_parser_stats;
struct UcFormatEntry {
    uint32_t key[7]{};
    VtxFmt format{};
    int stride = 0;
    bool valid = false;
};
UcFormatEntry uc_formats[8];
VtxFmt uc_vertex_format(int v, int& stride) {
    if (!uc_parser_on) {
        VtxFmt f = vtx_fmt(v);
        stride = vertex_size(f);
        return f;
    }
    const uint32_t key[] = {cp[0x30], cp[0x40], cp[0x50], cp[0x60], cp[0x70+v], cp[0x80+v], cp[0x90+v]};
    auto& e = uc_formats[v];
    if (e.valid && !std::memcmp(e.key,key,sizeof key)) {
        if (uc_parser_profile) uc_parser_stats.format_hits.fetch_add(1,std::memory_order_relaxed);
    } else {
        if (uc_parser_profile) uc_parser_stats.format_misses.fetch_add(1,std::memory_order_relaxed);
        e.format = vtx_fmt(v);
        e.stride = vertex_size(e.format);
        std::memcpy(e.key,key,sizeof key);
        e.valid = true;
    }
    stride = e.stride;
    return e.format;
}
// Skip only zero opcodes, never command payloads. Loads stay within the list.
size_t uc_zero_prefix(const uint8_t* p, size_t n) {
    size_t i = 0;
    for (; n-i >= 8; i+=8) {
        uint64_t word;
        std::memcpy(&word,p+i,8);
        if (word) break;
    }
    while (i<n && !p[i]) ++i;
    return i;
}
// an attribute's data: in the stream (direct) or in its array (indexed)]=])
    _uc_parser_replace([=[        VtxFmt f = vtx_fmt(op & 7);
        size_t len = 3 + (size_t)count * vertex_size(f);]=] [=[        int stride;
        VtxFmt f = uc_vertex_format(op & 7,stride);
        size_t len = 3 + (size_t)count * stride;]=])
    _uc_parser_replace([=[    while (off < size) {
        size_t k = parse(p + off, size - off, true);]=] [=[    while (off < size) {
        if (uc_parser_on && !p[off]) {
            size_t zeros = uc_zero_prefix(p+off,size-off);
            st.cmds += zeros;
            if (uc_parser_profile) {
                uc_parser_stats.padding.fetch_add(zeros,std::memory_order_relaxed);
                uc_parser_stats.runs.fetch_add(1,std::memory_order_relaxed);
            }
            off += zeros;
            continue;
        }
        size_t k = parse(p + off, size - off, true);]=])
    _uc_parser_replace([=[void gx_report() {]=] [=[void gx_report() {
    if (uc_parser_profile && uc_parser_on) {
        rt_log("UC_GX_PARSER format_hits=%llu format_misses=%llu padding_bytes=%llu padding_runs=%llu",
            (unsigned long long)uc_parser_stats.format_hits.load(std::memory_order_relaxed),
            (unsigned long long)uc_parser_stats.format_misses.load(std::memory_order_relaxed),
            (unsigned long long)uc_parser_stats.padding.load(std::memory_order_relaxed),
            (unsigned long long)uc_parser_stats.runs.load(std::memory_order_relaxed));
    }]=])
    message(STATUS "UC_GX_PARSER_CACHE built; runtime opt-in")
endif()
