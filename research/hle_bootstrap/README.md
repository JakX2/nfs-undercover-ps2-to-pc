# Lane B: HLE bootstrap (experimental)

**Status: scaffold only.** No handler is implemented, nothing here has been run
against the game, and no milestone is claimed. This lane exists to find out how
far the original game gets when the hardware boundary is replaced, and what
Undercover itself needs once it starts.

Lane A (`research/native_recomp`, branch `research/wii-native-recomp-preflight`)
stays the primary, faithful lane. Lane B never merges shortcuts into it
without proof (rule 4 below).

## What a Lane B result means

Reaching `main` with SDK functions replaced proves an **HLE-assisted startup**.
It is not a faithful boot and must be reported as such, with the list of
overridden functions next to it.

## Rules

1. **Hook the hardware boundary first, not the OS core.** The original
   scheduler, interrupt masking, threads and message queues stay translated and
   run natively, so register, memory-layout and callback semantics are kept.
   Only leaf routines that talk to hardware the runtime does not model are
   replaced. A handler may not simply return success; it must produce the state
   the original code's callers read.
2. **Real resources only.** A temporary disc stub may identify startup
   dependencies, but a missing asset read must stay a visible failure, never a
   silent zero fill. (Upstream's DVDReadAsyncPrio auto-binding gave a black
   screen by loading a DLL as zeros.)
3. **Measure continuous execution** from the original entry point. For each run
   record: farthest guest PC reached, the exact list of overridden functions,
   and whether `main` was entered by natural control flow.
4. **Keep the lanes independent.** Nothing moves into Lane A until the handler's
   behavior is checked against the faithful implementation.

## How binding works

Upstream NWiiRecomp (pinned `595f176`) turns a function into a call to a host
`void Name(CPUContext& ctx)` in two ways: a built-in name table (19 entries,
deliberately conservative) and a per-game `[hle_hooks]` TOML section that maps a
guest address to a handler name. The generated code then sets `ctx.pc = ctx.lr`.
Lane B uses the TOML route, so upstream's table is left alone.

Guest addresses come from the private original, so they never enter this
repository:

- `batch1_hooks.txt`: `GuestSymbol HostHandler` pairs (names only).
- `implemented.txt`: handlers that exist and have been checked. **Empty.**
- `make_hle_toml.py`: joins a batch file with the privately held symbol CSV and
  writes the `[hle_hooks]` TOML **outside** any git checkout. It fails closed on
  a missing symbol, an ambiguous symbol, or a handler not in `implemented.txt`.
  It refuses to write inside a git work tree. Reports hold names and counts only.

```sh
python3 research/hle_bootstrap/make_hle_toml.py \
  --symbols /private/symbols.csv \
  --batch research/hle_bootstrap/batch1_hooks.txt \
  --implemented research/hle_bootstrap/implemented.txt \
  --out /private/hle_hooks.toml --report /private/hle_report.json
```

Tests (synthetic, no game files):

```sh
python3 -m unittest discover -s research/hle_bootstrap -p "test_make_hle_toml.py" -v
```

## Batch 1

The hardware boundary the faithful lane is currently stuck behind: IPC/IOS
(`IPCInit`, `IPCCltInit`, `IOS_*`), `__OSInitSTM`, and bus/device init
(`EXIInit`, `__OSInitSram`, `SIInit`, `DVDInit`). All 16 names were checked to
resolve to exactly one function in the owner's original symbol table. GX, VI,
AX, PAD and DVD reads are deliberately later batches.

## Open items before any handler can run

- Generated `functions.h` in split mode declares a fixed list of handlers, so
  each new `HLE_*` symbol needs a declaration (a small patch on the pinned
  upstream, in the style of the existing V4-V6 patches).
- Each handler needs a spec taken from the original callers' reads, not from the
  function's name.
- Licensing: upstream NWiiRecomp's license is non-commercial only and covers
  derivative works. Resolve this before distributing anything built on it.

## Bounded original-entry call tracing (optional, no new workflow)

The pinned NWiiRecomp runtime already logs function-entry [CALL] records when
NWII_TRACE_CALLS=1; the private Windows builder already sets this flag.
trace_calls.py inspects the existing owner-private log and symbols.csv.
It holds up to 24 head entries, 24 tail entries, 128 first-seen function
entries and 4096 unique addresses,
rejects logs over 8 MiB, and prints **counts only** into public CI.
Individual addresses, symbol names and observer labels remain in an optional
owner-private report, under the ephemeral work directory.

Set UNDERCOVER_NATIVE_TRACE_SUMMARY=1 for the existing Windows owner build
to run the analyzer after execution. It does not patch game instructions,
enable an HLE hook or add a new GitHub workflow. Existing cleanup removes
the private report with the owner's scratch inputs.

Standalone private command:

    python3 research/hle_bootstrap/trace_calls.py --log /private/native.log --symbols /private/symbols.csv --exit-code 0 --private-report /private/trace.txt
    python3 -m unittest discover -s research/hle_bootstrap -p test_trace_calls.py -v

The public after_alarm_entries count records subsequent translated function-entry traces after a V1048 alarm-return marker; zero does not prove that no more guest instructions ran.
The original owner symbol CSV uses anonymized fn_<address> labels, so a
main_name_seen=0 value cannot determine whether original main was reached.
A zero exit is **zero_ambiguous** unless an independently instrumented
deliberate-exit marker exists. Existing entry traces do not prove returns.
Mid-function resumes and some HLE-overridden functions may be absent.
Neither this trace nor any source-only tests prove an original-game boot.

## In-process call tracer (`call_trace.h`, default off)

Unlike the `[CALL]` log above, this records function **entry and leave**, HLE
overrides, mid-function resumes and unknown dispatches, and says *why* the run
stopped. It is compiled in only with `-DNWII_CALL_TRACE=1` and active only with
`NWII_TRACE=1`; otherwise every macro is a no-op.

- `apply_call_trace.py <nwii_root>` patches the pinned `recompiler.cpp` (exact
  match, idempotent, fail-closed) and installs the header.
  `apply_call_trace.py --rewrite-exits <generated_dir>` turns every
  `std::_Exit(N)` in the generated tree into `NWII_TRACE_EXIT(N)`.
- Stop kinds: `deliberate_exit` (an observer called `_Exit`; this removes the
  "exit 0 is ambiguous" problem), `unknown_dispatch`, `crash`, `process_exit`.
  The row `NATIVE_TRACE_STOP kind=deliberate_exit` is what `trace_calls.py` matches.
- Bounded: head ring (`NWII_TRACE_HEAD`, 4096), tail ring (`NWII_TRACE_TAIL`,
  65536), first-seen function table. Identical consecutive resumes (a guest spin
  loop) are counted as `coalesced`, not stored, so a stall cannot flush history.
- Private: `NWII_TRACE_OUT=<dir>` writes `trace_events.bin`, `trace_functions.bin`
  and `trace_stop.txt` (registers, back-chain call frames). Stdout carries counts
  only. `inproc_trace.py` turns stdout into one public line
  (`NATIVE_INPROC_TRACE ... boot_verified=0`); its private report is refused
  inside a git checkout.
- Limits: `longjmp` skips LEAVE; the 19 built-in HLE names called directly are
  not wrapped; crash dumping is not async-signal-safe; only the first guest
  thread is traced. A "non-normal leave" is a function returning to the
  dispatcher at a PC other than its entry LR (e.g. a yield).

Tests: `g++ -std=c++20 -Wall -Wextra -Werror -DNWII_CALL_TRACE=1 -I research/hle_bootstrap research/hle_bootstrap/test_call_trace.cpp -o test_call_trace -pthread && ./test_call_trace`
and `python3 -m unittest discover -s research/hle_bootstrap -p "test_*.py"`.

**Status:** verified on a synthetic DOL only (real translator and runtime, Linux).
Not yet wired into `windows_full_build_v426.py`, not built with MSVC, not run on
the real game.
