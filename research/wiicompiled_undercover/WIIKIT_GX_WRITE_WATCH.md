# Windows texture write-watch feasibility pilot

This is shadow telemetry, not a texture fast path. No exact comparisons are
skipped and no game timing or rendering result is intentionally changed.
The pinned WiiKit uses a 4 GiB VirtualAlloc reservation with committed MEM1,
MEM2 and locked cache. Translated st8/st16/st32, uncached mirror writes,
locked-cache DMA, DI/IOS reads, GX copy/FIFO and native AX stores can all
modify guest RAM. Instrumenting only translated stores is insufficient.

Windows MEM_WRITE_WATCH tracks writes at page granularity. See
https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-getwritewatch
and the VirtualAlloc documentation. The optional reservation flag is enabled
only at process startup; allocation failure retries the original reservation.
The pilot polls and resets only eligible >=64 KiB MEM1/MEM2 snapshot ranges.
Shared per-page epochs preserve observed dirty pages across overlapping
snapshot resets. A token records the exact source, size and epoch before a
snapshot save. Comparisons always run memcmp first, then evaluate the shadow
candidate. No claims about concurrent-writer safety or complete OS coverage
are made. Unexpected status, granularity or page address disables telemetry.
The 8 MiB epoch table and tracking can add overhead.

Build: UC_GX_FASTPATH=ON, UC_GX_SNAPSHOTS=ON, UC_GX_WRITE_WATCH=ON.
Run: UC_GX_SNAPSHOTS=1, UC_GX_WRITE_WATCH=1, UC_GX_HASH_PROFILE=1.
Use the normal launcher with PerformanceLog, verify UC_GX_WRITE_WATCH reserve=1,
drive normally, and exit normally to collect UC_GX_WRITE_WATCH shutdown totals.
Unset UC_GX_WRITE_WATCH for ordinary play and an otherwise identical baseline.
No proprietary source or assets are included.

eligible = comparisons with a usable snapshot token and successful poll;
candidates = observed-clean candidate comparisons; candidate_bytes = requested
bytes of these comparisons, not measured bandwidth; false_clean = candidates
that exact comparison rejected; query_ms = elapsed time in GetWriteWatch
alone (not all tracker overhead); errors = fail-closed disable events.
Any false_clean invalidates a proposed skip path. Zero false_clean is not a
proof of safety. Query overhead, page false sharing, concurrent writes,
kernel-originated writes and actual snapshot savings still require Windows
measurements before considering a fast path. The diagnostic is not an FPS
optimization and must not be used to compare normal gameplay FPS directly.

Local validation: 200000 randomized page-generation checks and boundary/
overlap cases passed Clang optimized and ASan/UBSan builds. Linux mock
GetWriteWatch tests exercised overlapping ranges and exact snapshot
comparisons, including a deliberately unreported write that still returned
different via memcmp. Real Windows API behavior and the private integrated
Windows game build are unverified.

## Phase 2: pre/post shadow timing

Owner log perf-write-watch.log verified: 5850784 exact comparisons,
521387295328 requested bytes, 30862.115 ms inclusive comparison time;
3421532 write-watch calls, 2658.893 ms in API; 2899806 eligible checks,
700310 candidates, 147143102976 candidate bytes, zero false-clean or
errors. These are whole-session counters, not bandwidth or measured
savings. The original post-comparison candidate count is not evidence
of safe skipping before the comparison.

New runtime UC_GX_WRITE_WATCH_PHASE2=1 (also requires existing
UC_GX_WRITE_WATCH=1 and UC_GX_SNAPSHOTS=1). Preserve phase 1 when unset.
For eligible existing snapshots, poll/mark/check before memcmp; if
pre-clean, time exact comparison then poll again. Non-clean and failed
prechecks still perform exact comparison, without second poll. Always
return the original exact result. No changes to guest writes or save
ordering. Poll uses existing combined GetWriteWatch RESET and shared
page epochs. The extra poll intentionally adds diagnostic overhead.
No comparison is skipped. Existing API totals remain; old eligible
and candidate fields are phase-1-only and zero in phase 2.

UC_GX_WRITE_WATCH_PHASE2 shutdown counters:
attempted/eligible = token/range-qualified attempts and successful
pre-polls; candidates = pre-clean; candidate_bytes = requested bytes;
pre_ms = all attempted pre-probe time (including epoch scan and API);
exact_ms = measured memcmp time on pre-clean candidates only;
post_ms = all second-probe time; mismatch = pre-clean but memcmp differed;
post_dirty/post_failed = second probe dirty/unavailable;
stable = pre-clean and exact same and post-clean; stable_bytes and
stable_exact_ms describe this subset; stable_mismatch = both probes
clean but exact differed. Candidate partition:
candidates = post_dirty + post_failed + stable + stable_mismatch.
Any mismatch is evidence against an unconditional pre-clean skip;
even zero mismatches cannot establish safety for all writers. Compare
stable_exact_ms to pre_ms for a rough prospective cost estimate,
not a measured net gain (save tracking, write-watch page faults,
clock overhead and scheduling changes not included).

Use matched route/settings and exit normally. Build options unchanged.
No full Windows integration test yet. Locally compiled actual new
portable classifier and randomized test with Clang C++17
-Wall -Wextra -Werror -O2 and O1 ASan/UBSan, both 200000 cases passed.
Header git blob 3223da5a0a1570ce508735442a7d08f97b2930a6; test
268aa8c09329a4e7f00ed13e8de6a430cb376467. Windows wrapper edits checked
against existing source anchors, not executed locally. This milestone
does not claim an FPS increase.
