# Optional, owner-local disc I/O experiment. Disabled in normal release builds.
option(UC_PC_DISC_CACHE "Build optional RAM disc cache and read timing" OFF)
if(NOT UC_PC_DISC_CACHE)
    return()
endif()
if(NOT UC_PC_HOST)
    message(FATAL_ERROR "UC_PC_DISC_CACHE requires UC_PC_HOST")
endif()
set(_uc_disc_original "${WIIKIT_RUNTIME}/disc.cpp")
set(_uc_disc_owner "")
foreach(_target IN ITEMS wiikit_core wiikit_hw)
    get_target_property(_sources ${_target} SOURCES)
    if(_uc_disc_original IN_LIST _sources)
        if(_uc_disc_owner)
            message(FATAL_ERROR "Duplicate WiiKit disc.cpp owner")
        endif()
        set(_uc_disc_owner ${_target})
    endif()
endforeach()
if(NOT _uc_disc_owner)
    message(FATAL_ERROR "Pinned WiiKit disc.cpp owner missing")
endif()
file(READ "${_uc_disc_original}" _uc_disc)
string(REPLACE "\r\n" "\n" _uc_disc "${_uc_disc}")
function(_uc_disc_replace old new)
    string(FIND "${_uc_disc}" "${old}" first)
    string(FIND "${_uc_disc}" "${old}" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "Disc cache source anchor mismatch: ${old}")
    endif()
    string(REPLACE "${old}" "${new}" result "${_uc_disc}")
    set(_uc_disc "${result}" PARENT_SCOPE)
endfunction()
_uc_disc_replace([=[bool disc_open(const char* dir) {]=] [=[
namespace uc_disc_cache {
using Clock = std::chrono::steady_clock;
struct Free { void operator()(uint8_t* p) const { std::free(p); } };
struct Entry { std::unique_ptr<uint8_t, Free> data; size_t size; };
static std::map<std::string, Entry> cache;
static bool profiling() {
    static const bool enabled = [] { const char* s = std::getenv("UC_DISC_PROFILE"); return s && !std::strcmp(s,"1"); }();
    return enabled;
}
static void preload() {
    cache.clear();
    const char* s = std::getenv("UC_DISC_CACHE_MB");
    if (!s || !*s) return;
    unsigned mb = 0;
    for (; *s; ++s) {
        if (*s < '0' || *s > '9' || mb > 819) { rt_log("UC_DISC_CACHE invalid budget"); return; }
        mb = mb * 10 + unsigned(*s - '0');
    }
    if (!mb || mb > 8192) return;
    const uint64_t budget = uint64_t(mb) * 1024 * 1024;
    uint64_t loaded = 0;
    unsigned skipped = 0;
    const auto start = Clock::now();
    for (const auto& r : g_regions) {
        if (!r.size || cache.count(r.path)) continue;
        if (r.size > budget - loaded || r.size > SIZE_MAX) { ++skipped; continue; }
        const size_t n = static_cast<size_t>(r.size);
        std::unique_ptr<uint8_t, Free> data(static_cast<uint8_t*>(std::malloc(n)));
        if (!data) { ++skipped; continue; }
        FILE* f = std::fopen(r.path.c_str(), "rb");
        if (!f) { ++skipped; continue; }
        const size_t got = std::fread(data.get(), 1, n, f);
        std::fclose(f);
        if (got != n) { ++skipped; continue; }
        cache.emplace(r.path, Entry{std::move(data), n});
        loaded += n;
    }
    rt_log("UC_DISC_CACHE files=%llu bytes=%llu budget_mb=%u skipped=%u preload_ms=%.3f",
        (unsigned long long)cache.size(), (unsigned long long)loaded, mb, skipped,
        std::chrono::duration<double,std::milli>(Clock::now()-start).count());
}
struct Stats {
    uint64_t calls=0, bytes=0, cached=0, slow=0;
    double total=0, maximum=0;
    Clock::time_point since=Clock::now();
};
struct Sample {
    bool active=profiling();
    Clock::time_point start=active ? Clock::now() : Clock::time_point{};
    uint64_t off, bytes, cached=0;
    Sample(uint64_t o, size_t n):off(o),bytes(n) {}
    ~Sample() {
        if (!active) return;
        thread_local Stats st;
        const auto now=Clock::now();
        const double ms=std::chrono::duration<double,std::milli>(now-start).count();
        ++st.calls; st.bytes+=bytes; st.cached+=cached; st.total+=ms; st.maximum=std::max(st.maximum,ms);
        if (ms>=2.0) {
            if (++st.slow<=8) rt_log("UC_DISC_SLOW offset=%llX bytes=%llu cached=%llu ms=%.3f",
                (unsigned long long)off,(unsigned long long)bytes,(unsigned long long)cached,ms);
        }
        const double interval=std::chrono::duration<double,std::milli>(now-st.since).count();
        if (interval>=1000.0) {
            rt_log("UC_DISC_PERF interval_ms=%.3f calls=%llu bytes=%llu cached_bytes=%llu total_ms=%.3f max_ms=%.3f slow=%llu",
                interval,(unsigned long long)st.calls,(unsigned long long)st.bytes,(unsigned long long)st.cached,st.total,st.maximum,(unsigned long long)st.slow);
            st=Stats{};
        }
    }
};
static bool copy(const std::string& path, uint64_t pos, size_t n, uint8_t* out) {
    if (cache.empty()) return false;
    const auto it=cache.find(path);
    if (it==cache.end() || pos>it->second.size || n>it->second.size-pos) return false;
    std::memcpy(out,it->second.data.get()+size_t(pos),n);
    return true;
}
}
bool disc_open(const char* dir) {]=])
_uc_disc_replace([=[    std::sort(g_regions.begin(), g_regions.end(), [](const Region& a, const Region& b) { return a.off < b.off; });
    return true;]=] [=[    std::sort(g_regions.begin(), g_regions.end(), [](const Region& a, const Region& b) { return a.off < b.off; });
    uc_disc_cache::preload();
    return true;]=])
_uc_disc_replace([=[size_t disc_read(uint64_t off, void* dst, size_t n) {]=] [=[size_t disc_read(uint64_t off, void* dst, size_t n) {
    uc_disc_cache::Sample uc_sample(off,n);]=])
_uc_disc_replace([=[        if (a >= b) continue;
        FILE*& f = g_files[it->path];]=] [=[        if (a >= b) continue;
        if (uc_disc_cache::copy(it->path,a-it->off,size_t(b-a),out+(a-off))) {
            uc_sample.cached+=b-a;
            continue;
        }
        FILE*& f = g_files[it->path];]=])
string(PREPEND _uc_disc "#include <chrono>\n#include <cstdlib>\n#include <memory>\n#include <utility>\n")
set(_uc_disc_generated "${CMAKE_CURRENT_BINARY_DIR}/uc_disc_cache.cpp")
file(CONFIGURE OUTPUT "${_uc_disc_generated}" CONTENT "${_uc_disc}" @ONLY)
get_target_property(_sources ${_uc_disc_owner} SOURCES)
list(REMOVE_ITEM _sources "${_uc_disc_original}")
set_property(TARGET ${_uc_disc_owner} PROPERTY SOURCES "${_sources}")
target_sources(${_uc_disc_owner} PRIVATE "${_uc_disc_generated}")
target_include_directories(${_uc_disc_owner} PRIVATE "${WIIKIT_RUNTIME}")
message(STATUS "UC_PC_DISC_CACHE: optional UC_DISC_CACHE_MB and UC_DISC_PROFILE")
