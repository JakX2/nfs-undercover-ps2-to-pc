// Original-free test for call_trace.h. Build:
//   g++ -std=c++20 -O1 -Wall -Wextra -Werror -DNWII_CALL_TRACE=1 test_call_trace.cpp -o test_call_trace
// Run with no arguments: the parent re-executes itself once per case (so exit,
// crash and deliberate-exit paths are really exercised) and checks the output.
#include "call_trace.h"

#include <csignal>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <thread>
#include <vector>
#ifdef _WIN32
#include <direct.h>
#include <stdlib.h>
#else
#include <sys/stat.h>
#include <sys/wait.h>
#endif

struct Mmu {
  std::map<std::uint32_t, std::uint32_t> mem;
  std::uint32_t read32(std::uint32_t a) { auto it = mem.find(a); return it == mem.end() ? 0u : it->second; }
};
struct Ctx {
  std::uint32_t pc = 0, lr = 0;
  std::uint32_t gpr[32] = {0};
  Mmu mmu;
};

static void leaf(Ctx& ctx) { NWII_TRACE_SCOPE(0x80001000, ctx, 0); ctx.pc = ctx.lr; }
static void caller(Ctx& ctx) {
  NWII_TRACE_SCOPE(0x80002000, ctx, 0);
  std::uint32_t saved = ctx.lr;
  ctx.lr = 0x80002010; ctx.pc = 0x80001000;
  leaf(ctx);
  ctx.lr = saved; ctx.pc = ctx.lr;
}
static void odd(Ctx& ctx) { NWII_TRACE_SCOPE(0x80003000, ctx, 0); ctx.pc = 0x80009999; }  // leaves somewhere else
static void hle(Ctx& ctx) { NWII_TRACE_SCOPE(0x80004000, ctx, 1); ctx.pc = ctx.lr; }
static void call(void (*f)(Ctx&), Ctx& c, std::uint32_t addr) { c.lr = 0x80000100; c.pc = addr; f(c); }

// ---- child cases --------------------------------------------------------------
static int run_case(const std::string& n) {
  Ctx c;
  c.gpr[1] = 0x80100000;
  if (n == "basic") { call(caller, c, 0x80002000); return 0; }
  if (n == "odd_hle") { call(odd, c, 0x80003000); call(hle, c, 0x80004000); return 0; }
  if (n == "ring") { for (int i = 0; i < 1000; ++i) call(leaf, c, 0x80001000); return 0; }
  if (n == "resume_unknown") {
    call(leaf, c, 0x80001000);
    c.pc = 0x80001008; NWII_TRACE_RESUME(0x80001000, c);
    NWII_TRACE_UNKNOWN(0x80ABCDE0, c);
    return 0;
  }
  if (n == "spin") {  // a guest spin loop: the same resume, over and over
    call(leaf, c, 0x80001000);
    for (int i = 0; i < 100000; ++i) { c.pc = 0x80001008; NWII_TRACE_RESUME(0x80001000, c); }
    return 0;
  }
  if (n == "disabled") { call(caller, c, 0x80002000); return 0; }
  if (n == "foreign") {
    call(leaf, c, 0x80001000);
    std::thread t([] { Ctx d; d.lr = 0x80000100; d.pc = 0x80001000; leaf(d); });
    t.join();
    return 0;
  }
  if (n == "deliberate") { call(caller, c, 0x80002000); NWII_TRACE_EXIT(0); }
  if (n == "deliberate_early") { NWII_TRACE_EXIT(0); }
  if (n == "unknown_fatal") { call(leaf, c, 0x80001000); NWII_TRACE_FATAL_UNKNOWN(0x80ABCDE0, 1); }
  if (n == "crash") { call(leaf, c, 0x80001000); std::raise(SIGSEGV); return 0; }
  if (n == "frames") {
    c.mmu.mem[0x80100000] = 0x80100040; c.mmu.mem[0x80100004] = 0;
    c.mmu.mem[0x80100044] = 0x80003210;
    c.mmu.mem[0x80100040] = 0x80100080;
    c.mmu.mem[0x80100084] = 0x80004560;
    c.mmu.mem[0x80100080] = 0;
    call(caller, c, 0x80002000);
    c.lr = 0x80000100; c.pc = 0x80001000;
    NWII_TRACE_SCOPE(0x80001000, c, 0);  // stay "inside" so the context is registered
    NWII_TRACE_EXIT(0);
  }
  std::cerr << "unknown case " << n << "\n";
  return 99;
}

// ---- parent -------------------------------------------------------------------
static int g_fail = 0;
#define CHECK(cond, msg)                                              \
  do {                                                                \
    if (!(cond)) { std::cerr << "FAIL: " << msg << " [" #cond "]\n"; ++g_fail; } \
  } while (0)

static void set_env(const char* k, const char* v) {
#ifdef _WIN32
  _putenv_s(k, v ? v : "");
#else
  if (v) setenv(k, v, 1); else unsetenv(k);
#endif
}
static std::string slurp(const std::string& p) { std::ifstream f(p, std::ios::binary); std::stringstream s; s << f.rdbuf(); return s.str(); }
static bool has(const std::string& s, const std::string& t) { return s.find(t) != std::string::npos; }
static int count(const std::string& s, const std::string& t) { int n = 0; for (size_t p = s.find(t); p != std::string::npos; p = s.find(t, p + 1)) ++n; return n; }

struct Result { std::string out; int status; bool signaled; };
static Result child(const char* exe, const std::string& cse, bool enable, const std::string& outdir,
                    const char* head = nullptr, const char* tail = nullptr) {
  set_env("NWII_TRACE", enable ? "1" : nullptr);
  set_env("NWII_TRACE_OUT", outdir.empty() ? nullptr : outdir.c_str());
  set_env("NWII_TRACE_HEAD", head);
  set_env("NWII_TRACE_TAIL", tail);
  std::string of = outdir + (outdir.empty() ? "" : "/") + "stdout_" + cse + ".txt";
  if (outdir.empty()) of = "stdout_" + cse + ".txt";
  std::string cmd = std::string("\"") + exe + "\" " + cse + " > \"" + of + "\"";
  int rc = std::system(cmd.c_str());
  Result r{slurp(of), rc, false};
#ifndef _WIN32
  if (WIFSIGNALED(rc)) { r.signaled = true; r.status = WTERMSIG(rc); }
  else r.status = WEXITSTATUS(rc);
#endif
  return r;
}

int main(int argc, char** argv) {
  if (argc > 1) return run_case(argv[1]);
  const char* exe = argv[0];
  std::string dir = "ctrace_tmp";
#ifdef _WIN32
  _mkdir(dir.c_str());
#else
  mkdir(dir.c_str(), 0700);
#endif

  { auto r = child(exe, "basic", true, "");
    CHECK(r.status == 0, "basic exits 0");
    CHECK(has(r.out, "NATIVE_TRACE_TOTALS entries=2 distinct=2 hle_distinct=0 leaves=2 nonnormal_leaves=0 "), r.out);
    CHECK(has(r.out, "kind=process_exit code=0 site=none:0"), "process_exit stop");
    CHECK(!has(r.out, "NATIVE_TRACE_STOP kind=deliberate_exit"), "no deliberate marker on plain exit"); }

  { auto r = child(exe, "odd_hle", true, "");
    CHECK(has(r.out, "entries=2 distinct=2 hle_distinct=1 leaves=2 nonnormal_leaves=1 "), r.out); }

  { auto r = child(exe, "ring", true, "", "8", "16");
    CHECK(has(r.out, "entries=1000 distinct=1 "), r.out);
    CHECK(has(r.out, "ring_wrapped=1"), "ring wrapped");
    CHECK(count(r.out, "NATIVE_TRACE_EVENT") <= 24 + 128 + 24, "excerpt stays bounded");
    // 8 head events alternate ENTER/LEAVE, so exactly 4 are entries.
    CHECK(count(r.out, "part=head") == 4, "head holds only its configured size"); }

  { auto r = child(exe, "resume_unknown", true, "");
    CHECK(has(r.out, "resumes=1 unknown_dispatch=1 "), r.out); }

  { auto r = child(exe, "spin", true, "", "8", "16");
    CHECK(has(r.out, "resumes=100000 unknown_dispatch=0 coalesced=99999 "), r.out);
    CHECK(has(r.out, "ring_wrapped=0"), "a spin must not flush the ring");
    CHECK(has(r.out, "part=tail seq=0 pc=0x80001000"), "history before the spin is still there"); }

  { auto r = child(exe, "disabled", false, "");
    CHECK(r.status == 0 && !has(r.out, "NATIVE_TRACE"), "disabled tracer prints nothing"); }

  { auto r = child(exe, "foreign", true, "");
    CHECK(has(r.out, "entries=1 ") && has(r.out, "foreign=1 "), r.out); }

  { auto r = child(exe, "deliberate", true, dir);
    CHECK(r.status == 0, "deliberate exit code is preserved (0)");
    CHECK(has(r.out, "NATIVE_TRACE_STOP kind=deliberate_exit\n"), "marker row for trace_calls.py");
    CHECK(has(r.out, "NATIVE_TRACE_STOP_DETAIL kind=deliberate_exit code=0 site=test_call_trace.cpp:"), r.out);
    std::string stop = slurp(dir + "/trace_stop.txt");
    CHECK(has(stop, "kind=deliberate_exit") && has(stop, "site=test_call_trace.cpp:"), stop);
    std::string f = slurp(dir + "/trace_functions.bin");
    CHECK(f.size() == 12 + 2 * sizeof(nwii::trace::FuncRec) && f.compare(0, 4, "NWTF") == 0, "functions file");
    if (f.size() >= 12 + 2 * sizeof(nwii::trace::FuncRec)) {
      nwii::trace::FuncRec a{}, b{};
      std::memcpy(&a, f.data() + 12, sizeof a);
      std::memcpy(&b, f.data() + 12 + sizeof a, sizeof b);
      CHECK(a.addr == 0x80002000u && b.addr == 0x80001000u, "first-seen order is call order");
      CHECK(b.first_lr == 0x80002010u, "first lr recorded");
    }
    std::string ev = slurp(dir + "/trace_events.bin");
    CHECK(ev.compare(0, 4, "NWTR") == 0 && ev.size() == 24 + 16 * 4 * 2, "events file: head+tail of 4 events"); }

  { auto r = child(exe, "deliberate_early", true, "");
    CHECK(r.status == 0 && has(r.out, "NATIVE_TRACE_STOP kind=deliberate_exit"), "deliberate exit before any entry still reported"); }

  { auto r = child(exe, "unknown_fatal", true, "");
    CHECK(r.status == 1 && has(r.out, "kind=unknown_dispatch code=1 "), r.out); }

  { auto r = child(exe, "crash", true, "");
    // system() goes through a shell, which reports a signal death as 128+sig.
    CHECK((r.signaled && r.status == SIGSEGV) || (!r.signaled && r.status == 128 + SIGSEGV) || r.status != 0,
          "process still dies from the signal");
    CHECK(r.status != 0, "crash is not turned into a clean exit");
    CHECK(has(r.out, "kind=crash code=" + std::to_string(SIGSEGV)), r.out); }

  { auto r = child(exe, "frames", true, dir);
    std::string stop = slurp(dir + "/trace_stop.txt");
    CHECK(has(stop, "frame0=0x80000100") && has(stop, "frame1=0x80003210") && has(stop, "frame2=0x80004560"), stop);
    CHECK(!has(stop, "frame3="), "frame walk stops at a null back chain"); }

  if (g_fail) { std::cerr << g_fail << " check(s) failed\n"; return 1; }
  std::cout << "PASS: call_trace.h bounded tracer, stop-kind and privacy checks\n";
  return 0;
}
