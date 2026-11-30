# Same-executable native trace-flag A/B (original-free preparation)

This is a **default-off** helper for a possible future authenticated
issue #41 investigation, not an owner-original runner or an additional
private CI job. The current [V1420 owner run](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/46489677335)
must finish before deciding whether the experiment is warranted.

The helper `same_image_flag_compare.compare()` accepts an already compiled
private executable, one owner image, one configuration file, private scratch
directory and one complete launch environment. It launches the exact same
executable and DOL serially with `NWII_TRACE_CALLS=0` and `=1`. Every
`UNDERCOVER_*` gate and all other non-sandbox environment variables must
remain unchanged. The only allowed environment differences are
`NWII_TRACE_CALLS`, `NWII_TRACE_OUT`, `HOME`, and `USERPROFILE`.
Each launch receives the same byte-for-byte config, one 20-second default
deadline, and a distinct private log and native scope snapshot.

The executable, DOL and configuration are SHA-256 checked before, between
and after runs. Hash bytes and any original PCs/functions never reach public
stdout. The existing `native_scope_trace_public()` parser exposes only
bounded counters, stop category and last scope category. The raw report can
contain original addresses and MUST stay in ephemeral owner scratch; never
upload or commit it. The helper refuses scratch inside a Git worktree.

**Prerequisite:** independently compile the one private executable with
the optional `NWII_CALL_TRACE=1` instrumentation applied and activate
`NWII_TRACE=1` for both launches. This Python helper cannot confirm the
compiler flag was embedded and does not produce a translated binary.
A report absent on a crash leaves the comparison inconclusive. A trace
file only witnesses instrumented native C++ scopes, not a decoded guest
stack or full boot. Distinct sandbox paths may also affect behavior; a
measured flag-dependent result should be reproduced if it matters.

The optional `compare_with_confirmation()` wrapper runs the same immutable
image in **A/B** order first. If the two bounded outcomes differ, it repeats
them in **B/A** order with a new pair of separate private sandboxes (at most
four original-process launches, one executable build). It only reports
`reproduced=1` when each flag's redacted exit category, timeout status,
bounded native scope report and log-bounded status are identical across the
two orders, and both pairs have clean non-timeout trace reports. Missing or
invalid traces, a timeout, or inconsistent repeats remain **inconclusive**.
Matching categories cannot prove identical guest instruction paths or
establish causality; a private ordered path trace remains desirable for
further diagnosis. No user or CI job automatically calls this wrapper.

This is a source-only library and test suite. It is not automatically
called by the Windows builder or by any authenticated owner workflow.
Use private owner integration only after the current result justifies it.
Original-free test:

```sh
python -m unittest discover -s research/native_recomp -p test_same_image_flag_compare.py -v
```

## Ordered PPC callback-label path preparation (synthetic only)

The optional `wii_frontier_ordered_path_v1420.h` is a **separate,
not-yet-wired** C++ helper for the earlier V1420 concern that a count of
23 can hide two different paths. It maps each executed label to its
**relative index** within a privately authenticated, strictly ascending
table of callback labels. It retains a bounded 64-index sequence and a
deterministic diagnostic digest; comparison uses the full index sequence,
not the hash alone. Missing/ambiguous labels and overflow fail closed.
Its original-free C++ probe verifies that two paths with the **same
number of visits and identical endpoint** are distinguished.

The helper is not referenced by `wii_callback_frontier_v829.h`,
`wii_second_ack_live_v958.h`, the existing owner game executable or
any private runner. It therefore neither collects the current original
ordered path nor adds execution overhead to the in-progress V1420 build.
Future private integration requires separately verifying exact label
identity, retaining the ordered sequence only in ephemeral private
output, and deriving a baseline from reproducible owner runs.

### Synthetic integration with the existing callback witness

`test_callback_frontier_ordered_path_v1420.cpp` uses an independently
constructed 27-label PPC fixture with two branch outcomes. Both exercise
`CallbackFrontierWitness`, arrive at the same ordinal-3 terminal with
exactly **23 visits** and **three verified stores**, and preserve the
expected token-channel and zero-ID conditions. However, the routes take
different middle labels. The ordered-path helper must distinguish them
while accepting a repeat of the same route. This is a true native C++
witness integration test, **not an execution of proprietary game code**.
The C++ fixture and standalone helper are built on both Windows and Linux
by `test_frontier_ordered_path_v1420.py` in the existing source-only CI.
