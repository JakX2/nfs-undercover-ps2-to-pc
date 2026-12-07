# Included after the GX fast-path transformations; require each exact anchor.
option(UC_GX_SNAPSHOTS "Build bounded exact GX texture snapshots" OFF)
if(UC_GX_SNAPSHOTS)
    function(_uc_snapshot_replace old new)
        string(FIND "${_uc_gx}" "${old}" pos)
        if(pos LESS 0)
            message(FATAL_ERROR "GX snapshot patch anchor missing: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" result "${_uc_gx}")
        set(_uc_gx "${result}" PARENT_SCOPE)
    endfunction()
    _uc_snapshot_replace([=[#include "gxtex.h"]=] [=[#include "gxtex.h"
#include "gx_byte_snapshots.h"]=])
    _uc_snapshot_replace([=[struct TexKey {]=] [=[// Runtime opt-in permits same-binary A/B testing.
const bool uc_snapshots_on = [] { const char* s = std::getenv("UC_GX_SNAPSHOTS"); return s && std::strcmp(s, "1") == 0; }();
UcByteSnapshots uc_copy_snapshots(64u << 20), uc_tex_snapshots(128u << 20);
UcHashStats uc_snapshot_stats[2];
void uc_snapshot_stat(int k, size_t n, std::chrono::steady_clock::time_point t) {
    if (!uc_hash_profile) return;
    auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now() - t).count();
    uc_snapshot_stats[k].count.fetch_add(1, std::memory_order_relaxed);
    uc_snapshot_stats[k].bytes.fetch_add(n, std::memory_order_relaxed);
    uc_snapshot_stats[k].ns.fetch_add((uint64_t)ns, std::memory_order_relaxed);
}
UcByteSnapshots::Match uc_snapshot_compare(UcByteSnapshots& cache, uint32_t key, const uint8_t* src, size_t n) {
    if (!uc_snapshots_on) return UcByteSnapshots::Match::missing;
    auto t = uc_hash_profile ? std::chrono::steady_clock::now() : std::chrono::steady_clock::time_point{};
    auto result = cache.compare(key, src, n);
    if (result != UcByteSnapshots::Match::missing) uc_snapshot_stat(0, n, t);
    return result;
}
bool uc_snapshot_save(UcByteSnapshots& cache, uint32_t key, const uint8_t* src, size_t n) {
    if (!uc_snapshots_on) return false;
    auto t = uc_hash_profile ? std::chrono::steady_clock::now() : std::chrono::steady_clock::time_point{};
    bool ok = cache.save(key, src, n);
    if (ok) uc_snapshot_stat(1, n, t);
    return ok;
}
uint64_t uc_copy_identity(uint32_t addr, size_t n, UcHashKind kind) {
    const uint8_t* src = host(virt(addr));
    if (uc_snapshot_save(uc_copy_snapshots, addr, src, n)) return 0;
    return uc_hash_mem(src, n, kind);
}
bool uc_copy_matches(uint32_t addr, size_t n, uint64_t hash) {
    const uint8_t* src = host(virt(addr));
    auto match = uc_snapshot_compare(uc_copy_snapshots, addr, src, n);
    if (match != UcByteSnapshots::Match::missing) return match == UcByteSnapshots::Match::same;
    return uc_hash_mem(src, n, UC_HASH_COPY_BIND) == hash;
}

struct TexKey {]=])
    _uc_snapshot_replace([=[uc_hash_mem(host(virt(addr)), c->second.size, UC_HASH_COPY_BIND) == c->second.hash]=] [=[uc_copy_matches(addr, c->second.size, c->second.hash)]=])
    _uc_snapshot_replace([=[uc_hash_mem(host(virt(dest)), size, UC_HASH_COPY_STORE)]=] [=[uc_copy_identity(dest, size, UC_HASH_COPY_STORE)]=])
    _uc_snapshot_replace([=[uc_hash_mem(host(virt(addr)), c->second.size, UC_HASH_COPY_RAM)]=] [=[uc_copy_identity(addr, c->second.size, UC_HASH_COPY_RAM)]=])
    _uc_snapshot_replace([=[        uint64_t hh = uc_hash_mem(src, total, UC_HASH_TEXTURE);
        upload = fresh || hh != e.hash;
        e.hash = hh;]=] [=[        auto match = fresh ? UcByteSnapshots::Match::missing : uc_snapshot_compare(uc_tex_snapshots, e.id, src, total);
        if (match != UcByteSnapshots::Match::missing || (fresh && uc_snapshots_on)) {
            upload = fresh || match == UcByteSnapshots::Match::different;
            if (upload) e.hash = uc_snapshot_save(uc_tex_snapshots, e.id, src, total) ? 0 : uc_hash_mem(src, total, UC_HASH_TEXTURE);
        } else {
            uint64_t hh = uc_hash_mem(src, total, UC_HASH_TEXTURE);
            upload = fresh || hh != e.hash;
            e.hash = hh;
            if (upload && uc_snapshot_save(uc_tex_snapshots, e.id, src, total)) e.hash = 0;
        }]=])
    _uc_snapshot_replace([=[void gx_report() {]=] [=[void gx_report() {
    if (uc_snapshots_on && uc_exact::requested())
        rt_log("UC_GX_EXACT_AVX2 requested=1 supported=%d",int(uc_exact::supported()));
    if (uc_hash_profile && uc_snapshots_on) {
        for (int i = 0; i < 2; ++i) {
            auto& s = uc_snapshot_stats[i];
            rt_log("UC_GX_SNAPSHOT kind=%s count=%llu bytes=%llu total_ms=%.3f", i ? "save" : "compare",
                   (unsigned long long)s.count.load(std::memory_order_relaxed),
                   (unsigned long long)s.bytes.load(std::memory_order_relaxed),
                   s.ns.load(std::memory_order_relaxed) / 1e6);
        }
    }]=])
    include("${CMAKE_CURRENT_LIST_DIR}/gx_write_watch.cmake")
    target_include_directories(wiikit_hw PRIVATE "${CMAKE_CURRENT_LIST_DIR}")
    message(STATUS "UC_GX_SNAPSHOTS: built; set UC_GX_SNAPSHOTS=1 at runtime to enable")
endif()
