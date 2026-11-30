# Lane B: HLE bootstrap (experimental)

**Parent operating agreement:** [Continuous Boot Framework](../native_recomp/CONTINUOUS_BOOT_FRAMEWORK.md) and [current authenticated evidence](../native_recomp/CURRENT_BOOT_STATE.md). This lane remains optional and may not replace or reinterpret the faithful original-owner gates.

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


## Opt-in bounded native scope tracing (experimental)

The earlier `trace_calls.py` reads the existing `[CALL]` runtime log. It cannot
prove native C++ scope completion and can overfill the launch-log limit during
long execution. The separately gated `call_trace.h` + `apply_call_trace.py`
path instruments the **public pinned NWiiRecomp emitter**, not proprietary game
code, before translation. Original translated functions and HLE dispatch cases
receive bounded entry/scope-exit observations. A C++ scope exit is **not**
proof that a PowerPC return instruction executed. Repeated identical resume
pairs are coalesced, preserving the first occurrence and changed successors.

Set `UNDERCOVER_NATIVE_TRACE_CAPTURE=1` in an explicitly authorized existing
owner runner environment to opt in. Ordinary builds and synthetic owner builds
remain unchanged. The builder:
1. Applies the fail-closed emitter patch to its ephemeral pinned source tree.
2. Rewrites native `std::_Exit` calls in both generated C++ units and
   generated runtime/owner **headers** after applying the existing observers.
   The tracer's own `runtime/call_trace.h` is deliberately excluded to avoid
   self-recursion; the final exit code remains unchanged. The owner build
   additionally uses `--require-owner-observer`, failing before MSVC compile
   unless the real `wii_second_ack_live_v958.h` header contains at least one
   instrumented exit. This prevents a false-positive .cpp-only trace.
3. Compiles the generated executable with `NWII_CALL_TRACE=1`, launches with
   `NWII_TRACE=1` and `NWII_TRACE_CALLS=0`, and saves the bounded report in
   the private launch directory (`NWII_TRACE_OUT`).
4. Publishes **numeric counters, one fixed last-event category, and a
   bounded native C++ scope depth (0–32)** from the first two validated report
   lines. The last-event category is one of `none`, `enter`, `leave`, `resume`,
   `hle` or `unknown`, never a guest PC. The active 0–32 function identities
   are recorded only in the ephemeral **private** report. This is a C++ host
   scope chain, not a decoded PowerPC stack or proof of any guest return;
   a normal-process `atexit` callback may execute on another host thread.
   No guest addresses, source snippets, symbol names or register values are
   printed to CI. Existing strict original-startup audits are unchanged.
   If a process crashes before an explicit exit, the report may be absent.
   A host main() return or std::exit() emits `normal_process_exit` with an
   unknown exit code (-1 in the private report), distinct from an explicit
   `_Exit` stop. Neither case proves the guest executed a PPC return.
   An absent report must not be interpreted as a successful return.

The cap is 24 initial events, 64 recent events, 128 first distinct functions,
and 4096 unique function identities. The private file must be kept ephemeral,
never uploaded as a public artifact or committed. It is not designed as a
durable external release format.

Source-only verification is available on both Windows and Ubuntu via
`.github/workflows/wii-hle-trace-source.yml`, which authenticates against
the **public** upstream `595f176...` commit, syntax-checks the patched emitter,
and compiles/runs an original-free native tracer probe. None of those tests
substitute for an authenticated original-game launch.

To request an authenticated private trace, first verify the source-only job and
add this opt-in only to the existing owner job's private environment. Do **not**
launch a new V-number workflow or alter the strict boot-verification criteria.
