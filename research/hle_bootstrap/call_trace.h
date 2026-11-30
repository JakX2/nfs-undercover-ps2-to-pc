#pragma once
// Owner-authored, optional bounded trace of native-recompiled function scopes.
// No guest addresses or register contents are written to public stdout.
// A C++ scope exit is NOT evidence that the guest executed a PPC return.
#include <cstdint>
#include <cstdlib>

#if defined(NWII_CALL_TRACE) && NWII_CALL_TRACE == 1
#include <array>
#include <atomic>
#include <cstdio>
#include <cstring>
#include <mutex>
#include <new>
#include <unordered_set>

namespace undercover::native_trace {
enum : unsigned { ENTER=1, LEAVE=2, RESUME=3, HLE=4, UNKNOWN=5 };
struct Event {
    std::uint64_t sequence{};
    std::uint32_t kind{}, address{}, pc{}, lr{};
};
inline constexpr std::size_t HEAD=24, TAIL=64, FIRST=128, UNIQUE=4096;
inline constexpr std::size_t MAX_FRAMES=32;
// This is the native instrumented C++ scope chain, not a decoded PowerPC
// stack. Store only in the authenticated ephemeral private report.
inline thread_local std::array<std::uint32_t,MAX_FRAMES> active_frames{};
inline thread_local unsigned active_depth=0;

struct State {
    std::mutex lock;
    std::array<Event, HEAD> head{};
    std::array<Event, TAIL> tail{};
    std::array<Event, FIRST> first{};
    std::unordered_set<std::uint32_t> seen;
    std::uint64_t written=0, entries=0, scope_leaves=0, hle_entries=0;
    std::uint64_t resumes=0, unknown=0, overflow=0;
    std::atomic<std::uint64_t> coalesced{0};
    std::size_t head_count=0, first_count=0;

    void add(unsigned kind, std::uint32_t address, std::uint32_t pc, std::uint32_t lr) {
        std::lock_guard<std::mutex> guard(lock);
        const Event e{written++, kind, address, pc, lr};
        if (head_count < HEAD) head[head_count++]=e;
        tail[static_cast<std::size_t>(e.sequence % TAIL)]=e;
        if (kind==ENTER || kind==HLE) {
            ++entries;
            if (kind==HLE) ++hle_entries;
            if (seen.size()<UNIQUE) {
                if (seen.insert(address).second && first_count<FIRST) first[first_count++]=e;
            } else if (seen.find(address)==seen.end()) {
                ++overflow;
            }
        } else if (kind==LEAVE) ++scope_leaves;
        else if (kind==RESUME) ++resumes;
        else if (kind==UNKNOWN) ++unknown;
    }

    // Only the owner-private path receives addresses. The directory is
    // provided by the ephemeral CI work folder and removed by its cleanup.
    void snapshot(const char* why, int code, unsigned owner_site=0u,
                  unsigned origin=0u) noexcept {
        try {
            std::unique_lock<std::mutex> guard(lock,std::try_to_lock);
            if (!guard.owns_lock()) return;
            const char* dir=std::getenv("NWII_TRACE_OUT");
            if (dir && *dir && std::strlen(dir)<1024) {
                char path[1152]{};
                const std::size_t n=std::strlen(dir);
                std::memcpy(path,dir,n);
                const bool separator=(dir[n-1]!='/' && dir[n-1]!='\\');
                std::snprintf(path+n,sizeof(path)-n,"%s%s",separator?"/":"","native_trace.private.txt");
                if (FILE* f=std::fopen(path,"wbx")) {
                    std::fprintf(f,"PRIVATE OWNER TRACE. Never publish or upload.\n");
                    // Categorize the last observed host C++ scope event.
                    // Never publish the PC, LR, address, symbol or call order.
                    constexpr std::array<const char*,6> kinds={
                        "none","enter","leave","resume","hle","unknown"};
                    const auto kind=written?tail[static_cast<std::size_t>((written-1)%TAIL)].kind:0u;
                    const char* last=kind<kinds.size()?kinds[kind]:"none";
                    std::fprintf(f,"stop=%s code=%d entries=%llu leaves=%llu hle=%llu resumes=%llu coalesced=%llu unknown=%llu last=%s depth=%u\n",
                        why,code,static_cast<unsigned long long>(entries),
                        static_cast<unsigned long long>(scope_leaves),
                        static_cast<unsigned long long>(hle_entries),
                        static_cast<unsigned long long>(resumes),
                        static_cast<unsigned long long>(coalesced.load()),
                        static_cast<unsigned long long>(unknown),last,active_depth);
                    // Site ordinals come ONLY from the owner-authored PUBLIC
                    // observer header. The private frame addresses below
                    // are never copied into CI or a public diagnostic.
                    std::fprintf(f,"owner_exit_site=%u\n",owner_site);
                    // Only a bounded C++ file-kind enum, never a private PC
                    // or generated function name, leaves the runner.
                    std::fprintf(f,"exit_origin=%u\n",origin);
                    auto emit=[&](const char* part, const Event& e) {
                        std::fprintf(f,"%s seq=%llu kind=%u addr=0x%08x pc=0x%08x lr=0x%08x\n",
                            part,static_cast<unsigned long long>(e.sequence),e.kind,e.address,e.pc,e.lr);
                    };
                    for (std::size_t i=0;i<first_count;++i) emit("first",first[i]);
                    for (std::size_t i=0;i<head_count;++i) emit("head",head[i]);
                    const std::size_t t=static_cast<std::size_t>((written<TAIL)?written:TAIL);
                    const std::size_t begin=static_cast<std::size_t>((written>=TAIL)?written%TAIL:0);
                    for (std::size_t i=0;i<t;++i) emit("tail",tail[(begin+i)%TAIL]);
                    for (unsigned i=0;i<active_depth;++i)
                        std::fprintf(f,"frame%u=0x%08x\n",i,active_frames[i]);
                    std::fclose(f);
                }
            }
        } catch (...) {
            // Trace diagnostics cannot change the exit code of the game.
        }
    }
};

inline State& state() {
    // Deliberately never destroyed: the original runtime uses std::_Exit.
    static State* s=new State();
    return *s;
}
inline bool enabled() noexcept {
    static const bool active=[]{
        const char* env=std::getenv("NWII_TRACE");
        if (!(env && env[0]=='1' && env[1]=='\0')) return false;
        // A genuine host main() return or std::exit() bypasses the explicit
        // _Exit sites. Capture that termination separately. Its exit CODE
        // is unknown and it is never evidence of a guest PPC return.
        if (std::atexit([]{ state().snapshot("normal_process_exit",-1); })!=0)
            return false;
        return true;
    }();
    return active;
}
// Coalesce repeated native "resume then C++ scope exit" pairs. A spin loop
// must not overwrite the ring millions of times. Preserve a new event as soon
// as its entry/exit PCs or LR differ. This is diagnostic only, never execution.
struct PreviousResume {
    bool valid=false;
    std::uint32_t function=0, entrypc=0, entrylr=0, exitpc=0, exitlr=0;
};
inline thread_local PreviousResume previous{};
inline void record(unsigned kind,std::uint32_t fn,std::uint32_t pc,std::uint32_t lr) {
    if (enabled()) state().add(kind,fn,pc,lr);
}
template <typename Context> struct Scope {
    Context& ctx;
    std::uint32_t function, entrypc, entrylr;
    bool active, resumed, candidate, pushed;
    Scope(std::uint32_t fn,Context& c,unsigned hle)
      : ctx(c),function(fn),entrypc(c.pc),entrylr(c.lr),
        active(enabled()),resumed(false),candidate(false),pushed(false) {
        if (!active) return;
        if (active_depth<MAX_FRAMES) {
            active_frames[active_depth++]=fn;
            pushed=true;
        }
        resumed=(!hle && c.pc!=fn);
        if (resumed) {
            candidate=previous.valid && previous.function==fn &&
                      previous.entrypc==entrypc && previous.entrylr==entrylr;
            if (!candidate) record(RESUME,fn,entrypc,entrylr);
        } else {
            previous.valid=false;
            record(hle?HLE:ENTER,fn,entrypc,entrylr);
        }
    }
    ~Scope() {
        if (!active) return;
        if (resumed) {
            const bool same=candidate &&
                previous.exitpc==ctx.pc && previous.exitlr==ctx.lr;
            if (same) {
                state().coalesced.fetch_add(1,std::memory_order_relaxed);
                if (pushed && active_depth) --active_depth;
                return;
            }
            if (candidate) record(RESUME,function,entrypc,entrylr);
            record(LEAVE,function,ctx.pc,ctx.lr);
            previous={true,function,entrypc,entrylr,ctx.pc,ctx.lr};
        } else {
            record(LEAVE,function,ctx.pc,ctx.lr);
        }
        if (pushed && active_depth) --active_depth;
    }
    Scope(const Scope&)=delete;
    Scope& operator=(const Scope&)=delete;
};
template <typename Context>
inline void unknown(std::uint32_t target,Context& ctx) {
    previous.valid=false;
    record(UNKNOWN,target,ctx.pc,ctx.lr);
}
[[noreturn]] inline void stop_and_exit(int code,unsigned owner_site=0u,
                                       unsigned origin=0u) noexcept {
    if (enabled()) state().snapshot(code==0?"explicit_zero":"explicit_nonzero",
                                    code,owner_site,origin);
    std::_Exit(code);
}
} // namespace undercover::native_trace

#define NWII_TRACE_SCOPE(address, context, hle) \
    ::undercover::native_trace::Scope _nwiitrace_scope_((address),(context),(hle))
#define NWII_TRACE_UNKNOWN(target, context) \
    ::undercover::native_trace::unknown((target),(context))
#define NWII_TRACE_EXIT(code) ::undercover::native_trace::stop_and_exit((code))
#define NWII_TRACE_EXIT_SITE(site,code) ::undercover::native_trace::stop_and_exit((code),(site),1u)
#define NWII_TRACE_EXIT_CLASS(origin,code) ::undercover::native_trace::stop_and_exit((code),0u,(origin))
#else
#define NWII_TRACE_SCOPE(address, context, hle) ((void)0)
#define NWII_TRACE_UNKNOWN(target, context) ((void)0)
#define NWII_TRACE_EXIT(code) std::_Exit((code))
#define NWII_TRACE_EXIT_SITE(site,code) std::_Exit((code))
#define NWII_TRACE_EXIT_CLASS(origin,code) std::_Exit((code))
#endif
