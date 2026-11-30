// In-process bounded call tracer for NWiiRecomp output (opt-in, default off).
//
// Compiled in only with -DNWII_CALL_TRACE=1 and switched on at run time with
// NWII_TRACE=1. Without the define every macro below is a no-op (or the plain
// std:: call it replaced), so generated code is behaviorally unchanged.
//
// What it records, in bounded memory regardless of run length:
//   * ENTER/LEAVE of translated functions (and Lane B HLE wrappers), with
//     whether the function returned to its caller (pc == entry lr) or left
//     some other way (tail/redirect/context switch/idle);
//   * mid-function RESUMEs (guest thread resumes) and unknown dispatch targets;
//   * a first-seen function table (address, first lr, call count);
//   * WHY the process stopped: deliberate_exit (an observer's std::_Exit,
//     rewritten to NWII_TRACE_EXIT), unknown_dispatch, crash (signal),
//     process_exit, or a periodic running/stalled snapshot.
//
// Privacy: stdout (the owner-private launch log) gets bounded counters plus a
// small excerpt. NWII_TRACE_OUT=<private dir> additionally writes full
// head/tail/first-seen files. Nothing here is meant for public CI logs; the
// public summary is made from the counters by trace_calls.py (counts only).
//
// Limits (documented, not hidden): one guest thread is traced (others are
// counted as foreign); a guest longjmp over a frame skips that frame's LEAVE;
// built-in HLE handlers that are called directly (host symbol == guest name)
// are not wrapped and so are not traced; crash dumping is best effort and is
// not async-signal-safe.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <type_traits>

#ifdef NWII_CALL_TRACE
#include <atomic>
#include <chrono>
#include <csignal>
#include <cstring>
#include <memory>
#include <string>
#include <thread>

namespace nwii::trace {

enum : std::uint32_t { K_ENTER = 1, K_LEAVE = 2, K_RESUME = 3, K_UNKNOWN = 4 };
enum : std::uint32_t { F_HLE = 1, F_NORMAL = 2 };

namespace detail {
inline std::uint32_t env_u32(const char* n, std::uint32_t d) {
  const char* v = std::getenv(n);
  if (!v || !*v) return d;
  char* e = nullptr;
  unsigned long x = std::strtoul(v, &e, 10);
  return (e && *e == 0) ? static_cast<std::uint32_t>(x) : d;
}
inline bool env_on(const char* n) {
  const char* v = std::getenv(n);
  return v && v[0] == '1' && v[1] == 0;
}
inline std::uint32_t pow2_ceil(std::uint32_t v) {
  std::uint32_t p = 1;
  while (p < v && p < (1u << 26)) p <<= 1;
  return p;
}
inline const char* base_name(const char* p) {
  const char* b = p;
  for (const char* c = p; c && *c; ++c)
    if (*c == '/' || *c == '\\') b = c + 1;
  return b;
}
inline bool guest_ok(std::uint32_t a) {
  return (a & 3u) == 0 && ((a >= 0x80000000u && a < 0x81800000u) ||
                           (a >= 0x90000000u && a < 0x94000000u));
}
}  // namespace detail

inline const bool g_enabled = detail::env_on("NWII_TRACE");

struct Slot { std::atomic<std::uint32_t> w[4]; };
struct FuncRec {
  std::uint32_t addr, flags, nonnormal, first_lr;
  std::uint64_t first_seq, count;
};
struct Stop {
  const char* kind = "running";
  int code = 0;
  char site[96] = {0};
  int line = 0;
  std::uint32_t pc = 0, lr = 0, sp = 0, r[8] = {0};
  std::uint32_t frames[32] = {0};
  int nframes = 0;
  bool have_regs = false;
};

class Tracer {
 public:
  Tracer() {
    head_cap_ = detail::env_u32("NWII_TRACE_HEAD", 4096);
    tail_cap_ = detail::pow2_ceil(detail::env_u32("NWII_TRACE_TAIL", 65536));
    tmask_ = tail_cap_ - 1;
    head_.reset(new Slot[head_cap_ ? head_cap_ : 1]());
    tail_.reset(new Slot[tail_cap_]());
    table_.reset(new FuncRec[kTable]());
    order_.reset(new std::uint32_t[kTable / 4 * 3]());
    if (const char* o = std::getenv("NWII_TRACE_OUT")) out_ = o;
    install_signals();
    std::uint32_t secs = detail::env_u32("NWII_TRACE_SNAPSHOT_SECS", 0);
    if (secs && !out_.empty()) {
      wd_ = std::thread([this, secs] {
        std::uint64_t last = ~0ull;
        while (!stop_wd_.load()) {
          for (std::uint32_t i = 0; i < secs * 10 && !stop_wd_.load(); ++i)
            std::this_thread::sleep_for(std::chrono::milliseconds(100));
          if (stop_wd_.load() || fin_.load()) break;
          std::uint64_t now = seq_.load(std::memory_order_relaxed);
          write_private(now == last ? "stalled" : "running");
          last = now;
        }
      });
    }
  }
  ~Tracer() {
    stop_wd_.store(true);
    if (wd_.joinable()) wd_.join();
    finalize("process_exit", 0, nullptr, 0, false);
  }

  template <class C> bool claim(C& ctx) {
    static thread_local int owner = 0;
    if (owner == 1) return true;
    if (owner == 2) { foreign_.fetch_add(1, std::memory_order_relaxed); return false; }
    bool exp = false;
    if (claimed_.compare_exchange_strong(exp, true)) {
      owner = 1; ctxp_ = &ctx; cap_ = &capture_impl<C>; return true;
    }
    owner = 2; foreign_.fetch_add(1, std::memory_order_relaxed); return false;
  }

  void enter(std::uint32_t addr, std::uint32_t lr, std::uint32_t sp, std::uint32_t fl) {
    std::uint64_t s = rec(K_ENTER, fl, addr, lr, sp);
    ++enters_;
    if (FuncRec* f = find_or_insert(addr)) {
      if (f->count == 0) { f->first_seq = s; f->first_lr = lr; }
      f->flags |= fl;
      ++f->count;
    }
  }
  void leave(std::uint32_t addr, std::uint32_t pc, std::uint32_t sp, bool normal, std::uint32_t fl) {
    rec(K_LEAVE, fl | (normal ? F_NORMAL : 0u), addr, pc, sp);
    ++leaves_;
    if (!normal) {
      ++nonnormal_;
      if (FuncRec* f = find_or_insert(addr)) ++f->nonnormal;
    }
  }
  // A spin loop repeats one RESUME/UNKNOWN endlessly. Identical consecutive
  // events are counted (coalesced) instead of stored, so a stall cannot flush
  // the ring of the history that led into it.
  void resume(std::uint32_t fn, std::uint32_t pc, std::uint32_t sp) {
    ++resumes_;
    if (lk_ == K_RESUME && la_ == fn && lb_ == pc) { ++coalesced_; return; }
    rec(K_RESUME, 0, fn, pc, sp);
  }
  void unknown(std::uint32_t pc, std::uint32_t lr, std::uint32_t sp) {
    ++unknown_;
    if (lk_ == K_UNKNOWN && la_ == pc && lb_ == lr) { ++coalesced_; return; }
    rec(K_UNKNOWN, 0, pc, lr, sp);
  }

  void finalize(const char* kind, int code, const char* file, int line, bool in_signal) {
    bool exp = false;
    if (!fin_.compare_exchange_strong(exp, true)) return;
    // A plain process exit with nothing traced stays silent; deliberate exits,
    // unknown dispatch and crashes are always reported, even before any entry.
    if (std::strcmp(kind, "process_exit") == 0 && !enters_) return;
    stop_.kind = kind; stop_.code = code; stop_.line = line;
    if (file) std::snprintf(stop_.site, sizeof stop_.site, "%s", detail::base_name(file));
    if (cap_ && ctxp_) cap_(ctxp_, stop_, !in_signal);
    print_public();
    write_private(kind);
  }

 private:
  static constexpr std::uint32_t kTable = 1u << 17;

  void put(Slot& s, std::uint32_t kind, std::uint32_t fl, std::uint32_t a, std::uint32_t b, std::uint32_t c) {
    s.w[0].store(a, std::memory_order_relaxed);
    s.w[1].store(b, std::memory_order_relaxed);
    s.w[2].store(c, std::memory_order_relaxed);
    s.w[3].store((kind << 28) | ((fl & 0xFu) << 24), std::memory_order_relaxed);
  }
  std::uint64_t rec(std::uint32_t kind, std::uint32_t fl, std::uint32_t a, std::uint32_t b, std::uint32_t c) {
    std::uint64_t s = seq_.load(std::memory_order_relaxed);
    seq_.store(s + 1, std::memory_order_relaxed);
    if (s < head_cap_) put(head_[s], kind, fl, a, b, c);
    put(tail_[s & tmask_], kind, fl, a, b, c);
    lk_ = kind; la_ = a; lb_ = b;
    return s;
  }
  FuncRec* find_or_insert(std::uint32_t addr) {
    std::uint32_t i = ((addr >> 2) * 2654435761u) & (kTable - 1);
    for (std::uint32_t n = 0; n < kTable; ++n, i = (i + 1) & (kTable - 1)) {
      FuncRec& f = table_[i];
      if (f.addr == addr) return &f;
      if (f.addr == 0) {
        if (order_n_ >= kTable / 4 * 3) { ++table_overflow_; return nullptr; }
        f.addr = addr; order_[order_n_++] = i; return &f;
      }
    }
    ++table_overflow_;
    return nullptr;
  }

  template <class C> static void capture_impl(const void* p, Stop& s, bool frames) {
    C& c = *const_cast<C*>(static_cast<const C*>(p));
    s.pc = c.pc; s.lr = c.lr; s.sp = c.gpr[1];
    for (int i = 0; i < 8; ++i) s.r[i] = c.gpr[3 + i];
    s.have_regs = true;
    if (!frames) return;
    s.frames[s.nframes++] = c.lr;  // PPC EABI: LR register, then saved LRs up the back chain
    std::uint32_t cur = c.gpr[1];
    for (int i = 0; i < 30 && s.nframes < 32; ++i) {
      if (!detail::guest_ok(cur)) break;
      try {
        std::uint32_t prev = c.mmu.read32(cur);
        if (!detail::guest_ok(prev) || prev <= cur) break;
        s.frames[s.nframes++] = c.mmu.read32(prev + 4);
        cur = prev;
      } catch (...) { break; }
    }
  }

  static void sig_handler(int sig);
  void install_signals() {
    std::signal(SIGSEGV, &Tracer::sig_handler);
    std::signal(SIGILL, &Tracer::sig_handler);
    std::signal(SIGFPE, &Tracer::sig_handler);
    std::signal(SIGABRT, &Tracer::sig_handler);
  }

  void print_public() {
    std::uint32_t distinct = order_n_, hle = 0;
    for (std::uint32_t k = 0; k < order_n_; ++k) hle += (table_[order_[k]].flags & F_HLE) ? 1u : 0u;
    std::uint64_t total = seq_.load();
    std::printf("NATIVE_TRACE_TOTALS entries=%llu distinct=%u hle_distinct=%u leaves=%llu nonnormal_leaves=%llu "
                "resumes=%llu unknown_dispatch=%llu coalesced=%llu foreign=%llu table_overflow=%llu ring_wrapped=%d\n",
                (unsigned long long)enters_, distinct, hle, (unsigned long long)leaves_,
                (unsigned long long)nonnormal_, (unsigned long long)resumes_, (unsigned long long)unknown_,
                (unsigned long long)coalesced_, (unsigned long long)foreign_.load(), (unsigned long long)table_overflow_,
                total > tail_cap_ ? 1 : 0);
    std::printf("NATIVE_TRACE_STOP_DETAIL kind=%s code=%d site=%s:%d\n", stop_.kind, stop_.code,
                stop_.site[0] ? stop_.site : "none", stop_.line);
    // Bounded excerpt for the owner-private log: first 24 entries, first-seen
    // (up to 128 functions) and the last 24 entries.
    int shown = 0;
    for (std::uint64_t s = 0; s < head_cap_ && s < total && shown < 24; ++s) {
      Slot& e = head_[s];
      if ((e.w[3].load() >> 28) == K_ENTER) {
        std::printf("NATIVE_TRACE_EVENT part=head seq=%llu pc=0x%08x lr=0x%08x\n", (unsigned long long)s,
                    e.w[0].load(), e.w[1].load());
        ++shown;
      }
    }
    for (std::uint32_t k = 0; k < order_n_ && k < 128; ++k) {
      const FuncRec& f = table_[order_[k]];
      std::printf("NATIVE_TRACE_EVENT part=first_seen seq=%llu pc=0x%08x lr=0x%08x\n",
                  (unsigned long long)f.first_seq, f.addr, f.first_lr);
    }
    std::uint64_t lo = total > tail_cap_ ? total - tail_cap_ : 0;
    int want = 24;
    std::uint64_t pick[24];
    int np = 0;
    for (std::uint64_t s = total; s > lo && np < want;) {
      --s;
      if ((tail_[s & tmask_].w[3].load() >> 28) == K_ENTER) pick[np++] = s;
    }
    for (int k = np - 1; k >= 0; --k) {
      Slot& e = tail_[pick[k] & tmask_];
      std::printf("NATIVE_TRACE_EVENT part=tail seq=%llu pc=0x%08x lr=0x%08x\n", (unsigned long long)pick[k],
                  e.w[0].load(), e.w[1].load());
    }
    // Marker row kept byte-compatible with trace_calls.py's deliberate-exit detection.
    if (std::strcmp(stop_.kind, "deliberate_exit") == 0) std::printf("NATIVE_TRACE_STOP kind=deliberate_exit\n");
    std::fflush(stdout);
  }

  void write_private(const char* kind) {
    if (out_.empty()) return;
    auto path = [&](const char* n) { return out_ + "/" + n; };
    std::uint64_t total = seq_.load();
    if (std::FILE* f = std::fopen((path("trace_events.bin.tmp")).c_str(), "wb")) {
      std::uint32_t hc = static_cast<std::uint32_t>(total < head_cap_ ? total : head_cap_);
      std::uint32_t tc = static_cast<std::uint32_t>(total < tail_cap_ ? total : tail_cap_);
      std::fwrite("NWTR", 1, 4, f);
      std::uint32_t ver = 1;
      std::fwrite(&ver, 4, 1, f); std::fwrite(&hc, 4, 1, f); std::fwrite(&tc, 4, 1, f);
      std::fwrite(&total, 8, 1, f);
      auto dump = [&](Slot& s) { std::uint32_t v[4]; for (int i = 0; i < 4; ++i) v[i] = s.w[i].load(); std::fwrite(v, 4, 4, f); };
      for (std::uint32_t i = 0; i < hc; ++i) dump(head_[i]);
      for (std::uint64_t s = total - tc; s < total; ++s) dump(tail_[s & tmask_]);
      std::fclose(f);
      std::rename(path("trace_events.bin.tmp").c_str(), path("trace_events.bin").c_str());
    }
    if (std::FILE* f = std::fopen(path("trace_functions.bin.tmp").c_str(), "wb")) {
      std::fwrite("NWTF", 1, 4, f);
      std::uint32_t ver = 1, n = order_n_;
      std::fwrite(&ver, 4, 1, f); std::fwrite(&n, 4, 1, f);
      for (std::uint32_t k = 0; k < n; ++k) std::fwrite(&table_[order_[k]], sizeof(FuncRec), 1, f);
      std::fclose(f);
      std::rename(path("trace_functions.bin.tmp").c_str(), path("trace_functions.bin").c_str());
    }
    if (std::FILE* f = std::fopen(path("trace_stop.txt.tmp").c_str(), "w")) {
      std::fprintf(f, "kind=%s\ncode=%d\nsite=%s:%d\ntotal_events=%llu\n", kind, stop_.code,
                   stop_.site[0] ? stop_.site : "none", stop_.line, (unsigned long long)total);
      if (stop_.have_regs) {
        std::fprintf(f, "pc=0x%08x\nlr=0x%08x\nsp=0x%08x\n", stop_.pc, stop_.lr, stop_.sp);
        for (int i = 0; i < 8; ++i) std::fprintf(f, "r%d=0x%08x\n", 3 + i, stop_.r[i]);
        for (int i = 0; i < stop_.nframes; ++i) std::fprintf(f, "frame%d=0x%08x\n", i, stop_.frames[i]);
      }
      std::fclose(f);
      std::rename(path("trace_stop.txt.tmp").c_str(), path("trace_stop.txt").c_str());
    }
  }

  std::uint32_t head_cap_ = 0, tail_cap_ = 0, tmask_ = 0, order_n_ = 0;
  std::unique_ptr<Slot[]> head_, tail_;
  std::unique_ptr<FuncRec[]> table_;
  std::unique_ptr<std::uint32_t[]> order_;
  std::atomic<std::uint64_t> seq_{0};
  std::uint64_t enters_ = 0, leaves_ = 0, nonnormal_ = 0, resumes_ = 0, unknown_ = 0, table_overflow_ = 0, coalesced_ = 0;
  std::uint32_t lk_ = 0, la_ = 0, lb_ = 0;
  std::atomic<std::uint64_t> foreign_{0};
  std::atomic<bool> claimed_{false}, fin_{false}, stop_wd_{false};
  const void* ctxp_ = nullptr;
  void (*cap_)(const void*, Stop&, bool) = nullptr;
  Stop stop_;
  std::string out_;
  std::thread wd_;
};

inline Tracer*& self_ptr() { static Tracer* p = nullptr; return p; }
inline Tracer& T() {
  static Tracer t;
  self_ptr() = &t;
  return t;
}
inline void Tracer::sig_handler(int sig) {
  if (Tracer* t = self_ptr()) t->finalize("crash", sig, nullptr, 0, true);
  std::signal(sig, SIG_DFL);
  std::raise(sig);
}

template <class C> struct Scope {
  C* c; std::uint32_t addr, lr, fl; bool active;
  Scope(std::uint32_t a, C& ctx, std::uint32_t flags) : c(&ctx), addr(a), lr(ctx.lr), fl(flags), active(false) {
    if (!g_enabled || ctx.pc != a) return;
    Tracer& t = T();
    if (!t.claim(ctx)) return;
    active = true;
    t.enter(a, ctx.lr, ctx.gpr[1], flags);
  }
  ~Scope() {
    if (active) T().leave(addr, c->pc, c->gpr[1], c->pc == lr, fl);
  }
  Scope(const Scope&) = delete;
  Scope& operator=(const Scope&) = delete;
};
template <class C> inline void resume(std::uint32_t fn, C& ctx) {
  if (!g_enabled) return;
  Tracer& t = T();
  if (t.claim(ctx)) t.resume(fn, ctx.pc, ctx.gpr[1]);
}
template <class C> inline void unknown_dispatch(std::uint32_t pc, C& ctx) {
  if (!g_enabled) return;
  Tracer& t = T();
  if (t.claim(ctx)) t.unknown(pc, ctx.lr, ctx.gpr[1]);
}
[[noreturn]] inline void deliberate_exit(int code, const char* file, int line) {
  if (g_enabled) T().finalize("deliberate_exit", code, file, line, false);
  std::fflush(stdout);
  std::_Exit(code);
}
[[noreturn]] inline void fatal_unknown(std::uint32_t, int code) {
  if (g_enabled) T().finalize("unknown_dispatch", code, nullptr, 0, false);
  std::fflush(stdout);
  std::exit(code);
}
}  // namespace nwii::trace

#define NWII_TRACE_SCOPE(a, c, f) ::nwii::trace::Scope<std::remove_reference_t<decltype(c)>> _nwii_ts((a), (c), (f))
#define NWII_TRACE_RESUME(a, c) ::nwii::trace::resume((a), (c))
#define NWII_TRACE_UNKNOWN(pc, c) ::nwii::trace::unknown_dispatch((pc), (c))
#define NWII_TRACE_FATAL_UNKNOWN(pc, code) ::nwii::trace::fatal_unknown((pc), (code))
#define NWII_TRACE_EXIT(code) ::nwii::trace::deliberate_exit((code), __FILE__, __LINE__)
#else  // NWII_CALL_TRACE not defined: everything compiles away
#define NWII_TRACE_SCOPE(a, c, f) ((void)0)
#define NWII_TRACE_RESUME(a, c) ((void)0)
#define NWII_TRACE_UNKNOWN(pc, c) ((void)0)
#define NWII_TRACE_FATAL_UNKNOWN(pc, code) std::exit(code)
#define NWII_TRACE_EXIT(code) std::_Exit(code)
#endif
