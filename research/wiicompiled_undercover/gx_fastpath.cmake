# Opt-in hot-path fixes, applied to a build-local pinned GX source copy.
option(UC_GX_FASTPATH "Avoid redundant GX trace exchanges and texture-map scans" OFF)
if(UC_GX_FASTPATH)
    set(_uc_gx_original "${WIIKIT_RUNTIME}/gx.cpp")
    file(SHA256 "${_uc_gx_original}" _uc_gx_sha)
    if(NOT _uc_gx_sha STREQUAL "41ab3aaa4414cb10b79f7cc9e5c9e12f3ed61d16ce3e095269e3d7216eac588a")
        message(FATAL_ERROR "Unexpected WiiKit gx.cpp identity")
    endif()
    file(READ "${_uc_gx_original}" _uc_gx)
    # Only the render thread posts a trace request; the GX consumer still
    # claims it atomically, but does not execute a locked RMW on every command.
    string(REPLACE [=[if (!f && trace_next.exchange(false))]=]
                   [=[if (!f && trace_next.load(std::memory_order_relaxed) && trace_next.exchange(false))]=]
                   _uc_gx "${_uc_gx}")
    string(REPLACE [=[uint32_t used_maps() {]=] [=[bool uc_used_maps_dirty = true;
uint32_t uc_used_maps_cached = 0;
uint32_t used_maps() {
    if (!uc_used_maps_dirty) return uc_used_maps_cached;]=] _uc_gx "${_uc_gx}")
    string(REPLACE [=[    return used;
}]=] [=[    uc_used_maps_cached = used;
    uc_used_maps_dirty = false;
    return used;
}]=] _uc_gx "${_uc_gx}")
    string(REPLACE [=[    bp[reg] = (bp[reg] & ~bp_mask) | (val & bp_mask);]=] [=[    uint32_t previous = bp[reg];
    bp[reg] = (previous & ~bp_mask) | (val & bp_mask);
    if (previous != bp[reg] && (reg == 0x00 || reg == 0x27 || (reg >= 0x28 && reg <= 0x2f)))
        uc_used_maps_dirty = true;]=] _uc_gx "${_uc_gx}")
    string(REPLACE [=[void sync_textures() {
    uint32_t todo]=] [=[void sync_textures() {
    if (!tex_dirty) return;
    uint32_t todo]=] _uc_gx "${_uc_gx}")
    # Optional cumulative per-category measurement. No hashing algorithm or
    # texture invalidation changes. Enable for a single profiling run only.
    string(REPLACE [=[// ---- textures --------------------------------------------------------------------------------]=] [=[enum UcHashKind { UC_HASH_COPY_BIND, UC_HASH_PALETTE, UC_HASH_TEXTURE, UC_HASH_COPY_STORE, UC_HASH_COPY_RAM, UC_HASH_KINDS };
struct UcHashStats { std::atomic<uint64_t> count{0}, bytes{0}, ns{0}; };
UcHashStats uc_hash_stats[UC_HASH_KINDS];
const bool uc_hash_profile = [] { const char* s = std::getenv("UC_GX_HASH_PROFILE"); return s && std::strcmp(s, "1") == 0; }();
uint64_t uc_hash_mem(const uint8_t* p, size_t n, UcHashKind kind) {
    if (!uc_hash_profile) return hash_mem(p, n);
    auto t = std::chrono::steady_clock::now();
    uint64_t result = hash_mem(p, n);
    auto ns = std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now() - t).count();
    auto& stat = uc_hash_stats[kind];
    stat.count.fetch_add(1, std::memory_order_relaxed);
    stat.bytes.fetch_add(n, std::memory_order_relaxed);
    stat.ns.fetch_add((uint64_t)ns, std::memory_order_relaxed);
    return result;
}

// ---- textures --------------------------------------------------------------------------------]=] _uc_gx "${_uc_gx}")
    string(REPLACE [=[hash_mem(host(virt(addr)), c->second.size) == c->second.hash]=] [=[uc_hash_mem(host(virt(addr)), c->second.size, UC_HASH_COPY_BIND) == c->second.hash]=] _uc_gx "${_uc_gx}")
    string(REPLACE [=[hash_mem(pal, n) ^ tfmt]=] [=[uc_hash_mem(pal, n, UC_HASH_PALETTE) ^ tfmt]=] _uc_gx "${_uc_gx}")
    string(REPLACE [=[hash_mem(src, total)]=] [=[uc_hash_mem(src, total, UC_HASH_TEXTURE)]=] _uc_gx "${_uc_gx}")
    string(REPLACE [=[hash_mem(host(virt(dest)), size)]=] [=[uc_hash_mem(host(virt(dest)), size, UC_HASH_COPY_STORE)]=] _uc_gx "${_uc_gx}")
    string(REPLACE [=[c->second.hash = hash_mem(host(virt(addr)), c->second.size);]=] [=[c->second.hash = uc_hash_mem(host(virt(addr)), c->second.size, UC_HASH_COPY_RAM);]=] _uc_gx "${_uc_gx}")
    string(REPLACE [=[void gx_report() {]=] [=[void gx_report() {
    if (uc_hash_profile) {
        static const char* names[] = {"copy_bind", "palette", "texture", "copy_store", "copy_ram"};
        for (int i = 0; i < UC_HASH_KINDS; ++i) {
            auto& s = uc_hash_stats[i];
            rt_log("UC_GX_HASH kind=%s count=%llu bytes=%llu total_ms=%.3f", names[i],
                   (unsigned long long)s.count.load(std::memory_order_relaxed),
                   (unsigned long long)s.bytes.load(std::memory_order_relaxed),
                   s.ns.load(std::memory_order_relaxed) / 1e6);
        }
    }]=] _uc_gx "${_uc_gx}")
    include("${CMAKE_CURRENT_LIST_DIR}/gx_snapshots.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/gx_parser.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/gx_records.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/gx_vertex_simd.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/gx_desync.cmake")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_peek_perf.cmake")
    if(UC_RENDERER_PERF AND UC_EFB_GATHER)
        include("${CMAKE_CURRENT_LIST_DIR}/pc_efb_compact_gx.cmake")
    endif()
    target_include_directories(wiikit_hw PRIVATE "${CMAKE_CURRENT_LIST_DIR}")
    set(_uc_gx_generated "${CMAKE_CURRENT_BINARY_DIR}/uc_gx_fastpath.cpp")
    file(CONFIGURE OUTPUT "${_uc_gx_generated}" CONTENT "${_uc_gx}" @ONLY)
    get_target_property(_uc_gx_sources wiikit_hw SOURCES)
    if(NOT _uc_gx_original IN_LIST _uc_gx_sources)
        message(FATAL_ERROR "Unexpected WiiKit GX source layout")
    endif()
    list(REMOVE_ITEM _uc_gx_sources "${_uc_gx_original}")
    set_property(TARGET wiikit_hw PROPERTY SOURCES "${_uc_gx_sources}")
    target_sources(wiikit_hw PRIVATE "${_uc_gx_generated}")
    message(STATUS "UC_GX_FASTPATH: enabled; texture hashes unchanged")
endif()
