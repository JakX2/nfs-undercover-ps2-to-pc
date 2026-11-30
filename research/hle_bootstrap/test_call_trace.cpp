// Original-free native tracer test. This is not a game executable.
#include "call_trace.h"
#include <cstdint>
#include <cstdlib>
#include <cstring>

struct CPU {
    std::uint32_t pc=0,lr=0;
};
static void native_function(CPU& ctx) {
    NWII_TRACE_SCOPE(0x80004000u,ctx,0);
    ctx.pc=0x80004004u;
}
static void hle_function(CPU& ctx) {
    NWII_TRACE_SCOPE(0x80005000u,ctx,1);
    ctx.pc=ctx.lr;
}
static void resumed_function(CPU& ctx) {
    NWII_TRACE_SCOPE(0x80004000u,ctx,0);
    ctx.pc=0x80004010u;
}

[[noreturn]] static void stop_inside_scope(CPU& ctx) {
    NWII_TRACE_SCOPE(0x80006000u,ctx,0);
    NWII_TRACE_EXIT(17);
}

[[noreturn]] static void deep_stop(CPU& ctx,std::uint32_t level) {
    const auto fn=0x80007000u+level*4u;
    ctx.pc=fn;
    NWII_TRACE_SCOPE(fn,ctx,0);
    if (level==40u) NWII_TRACE_EXIT(44);
    deep_stop(ctx,level+1u);
}

int main(int argc,char** argv) {
    if (argc!=2) return 2;
    CPU ctx{};
    ctx.pc=0x80004000u;
    ctx.lr=0x80004100u;
    native_function(ctx);
    for (int i=0;i<5000;++i) {
        ctx.pc=0x80004008u;
        resumed_function(ctx);
    }
    NWII_TRACE_UNKNOWN(0x80008800u,ctx);
    ctx.pc=0x80005000u;
    hle_function(ctx);
    if (std::strcmp(argv[1],"disabled")==0) NWII_TRACE_EXIT(0);
    if (std::strcmp(argv[1],"normal")==0) return 0;
    if (std::strcmp(argv[1],"host-exit")==0) std::exit(5);
    if (std::strcmp(argv[1],"deep-stop")==0) {
        deep_stop(ctx,0u);
    }
    if (std::strcmp(argv[1],"stop-inside")==0) {
        ctx.pc=0x80006000u;
        stop_inside_scope(ctx);
    }
#if defined(NWII_CALL_TRACE) && NWII_CALL_TRACE == 1
    if (std::strcmp(argv[1],"overflow")==0) {
        for (std::uint32_t i=0;i<5000u;++i) {
            ctx.pc=0x80010000u+4u*i;
            undercover::native_trace::Scope scope(ctx.pc,ctx,0u);
        }
        const auto& s=undercover::native_trace::state();
        if (s.seen.size()!=undercover::native_trace::UNIQUE ||
            s.first_count!=undercover::native_trace::FIRST ||
            s.overflow==0u || s.head_count!=undercover::native_trace::HEAD)
            return 82;
        NWII_TRACE_EXIT(0);
    }
    if (std::strcmp(argv[1],"check")==0) {
        const auto& s=undercover::native_trace::state();
        if (s.entries!=2 || s.hle_entries!=1 || s.scope_leaves!=3 ||
            s.resumes!=1 || s.unknown!=1 || s.coalesced.load()!=4999)
            return 81;
        NWII_TRACE_EXIT(0);
    }
#endif
    return 3;
}
