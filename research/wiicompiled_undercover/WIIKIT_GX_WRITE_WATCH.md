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
