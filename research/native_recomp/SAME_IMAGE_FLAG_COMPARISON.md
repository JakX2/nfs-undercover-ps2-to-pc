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

This is a source-only library and test suite. It is not automatically
called by the Windows builder or by any authenticated owner workflow.
Use private owner integration only after the current result justifies it.
Original-free test:

```sh
python -m unittest discover -s research/native_recomp -p test_same_image_flag_compare.py -v
```
