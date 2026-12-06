# Windows-only shadow telemetry. Exact comparisons always remain authoritative.
option(UC_GX_WRITE_WATCH "Measure texture write-watch candidates (no skipped comparisons)" OFF)
if(UC_GX_WRITE_WATCH)
    if(NOT WIN32 OR NOT UC_GX_SNAPSHOTS OR NOT UC_GX_FASTPATH)
        message(FATAL_ERROR "UC_GX_WRITE_WATCH requires Windows, GX fastpath and snapshots")
    endif()
    get_target_property(watch_sources wiikit_core SOURCES)
    set(watch_original "${WIIKIT_RUNTIME}/mem.cpp")
    if(NOT watch_original IN_LIST watch_sources)
        message(FATAL_ERROR "GX write watch: unexpected memory source layout")
    endif()
    file(READ "${watch_original}" watch_mem)
    set(anchor [=[    void* base = VirtualAlloc(nullptr, span, MEM_RESERVE, PAGE_NOACCESS);]=])
    string(FIND "${watch_mem}" "${anchor}" first)
    string(FIND "${watch_mem}" "${anchor}" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "GX write watch: memory reservation anchor mismatch")
    endif()
    set(replacement [=[    const char* watch_env = std::getenv("UC_GX_WRITE_WATCH");
    const bool watch = watch_env && std::strcmp(watch_env,"1")==0;
    void* base = VirtualAlloc(nullptr, span, MEM_RESERVE | (watch ? MEM_WRITE_WATCH : 0), PAGE_NOACCESS);
    if (watch) {
        std::fprintf(stderr,"UC_GX_WRITE_WATCH reserve=%d\n",int(base!=nullptr));
        if (!base) base = VirtualAlloc(nullptr, span, MEM_RESERVE, PAGE_NOACCESS);
    }]=])
    string(REPLACE "${anchor}" "${replacement}" watch_mem "${watch_mem}")
    string(PREPEND watch_mem "#include <cstdlib>\n#include <cstring>\n")
    set(watch_generated "${CMAKE_CURRENT_BINARY_DIR}/uc_mem_write_watch.cpp")
    file(CONFIGURE OUTPUT "${watch_generated}" CONTENT "${watch_mem}" @ONLY)
    list(REMOVE_ITEM watch_sources "${watch_original}")
    set_property(TARGET wiikit_core PROPERTY SOURCES "${watch_sources}")
    target_sources(wiikit_core PRIVATE "${watch_generated}")
    target_compile_definitions(wiikit_hw PRIVATE UC_GX_WRITE_WATCH=1)
    _uc_snapshot_replace([=[void gx_report() {]=] [=[void gx_report() {
    uc_gx_write_watch().report();]=])
    message(STATUS "UC_GX_WRITE_WATCH: shadow diagnostic, runtime opt-in, exact comparison retained")
endif()
