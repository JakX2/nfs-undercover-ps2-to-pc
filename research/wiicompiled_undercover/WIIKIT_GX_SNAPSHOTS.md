# Bounded exact texture snapshots

Owner scale-2 1f9678a session: normal exit, 14728 GX frames, 12138
presents, 7010 texture uploads, 1578 EFB readbacks, zero shader links.
123 post-DSP-restart intervals with texture work >=4 ms/frame:
4908 frames / 123.116699 seconds = 39.865 FPS, 8.061 ms texture work
per frame, 7.844 ms renderer work per frame, 4.566 ms/readback.
Previous scale-2 estimate 40.241 FPS. Unsynchronized manually played
races and added hash profiling overhead prevent a causal comparison.

Cumulative session hash statistics: copy_bind 127417311232 bytes /
23304.395 ms; palette 316271904 / 70.261; texture 104377769984 /
19714.887; copy_store 53580268544 / 9778.605; copy_ram 0.
Total 285691621664 bytes, 52868.148 ms. Not gameplay-only time.

UC_GX_SNAPSHOTS (CMake option, requires UC_GX_FASTPATH=ON) adds a
runtime opt-in with the same environment variable set to 1. Existing
copy metadata and texture IDs still determine the identity key.
Replace the original hash comparison with exact byte comparison
where retained; save exact bytes when copy registration or ordinary
texture upload changes the reference. All existing invalidation and
copy-to-RAM refresh points retained. 64 MiB EFB and 128 MiB regular
texture payload budgets, plus map bookkeeping; no eviction of unrelated
entries, original hashing on budget/allocation failure. An oversized
replacement removes stale snapshot before falling back. Palettes retain
original hash behavior. No intentional rendering quality changes.

Clang 17 C++20 Release generated GX object compiled against pinned source.
Standalone test (assertions enabled) 10000 randomized operations against
a reference map and boundary tests passed, including ASan+UBSan.
Synthetic 40000 unchanged 128 KiB comparisons across 32 regions:
1179.297 ms original hash / 112.792 ms exact compare. Sanitized:
1190.713 / 168.737 ms. Not a game speedup estimate; capture/save costs,
working-set locality, integration and Windows runtime remain to validate.

Build with -DUC_GX_FASTPATH=ON -DUC_GX_SNAPSHOTS=ON and
-DUC_RENDERER_PERF=ON. Run with UC_GX_SNAPSHOTS=1,
UC_GX_HASH_PROFILE=1, WIIKIT_PERF=1, scale 2 and audio enabled.
Compare same race; exit normally for counters. UC_GX_SNAPSHOT reports
save and compare counts, requested bytes (not actual memcmp bytes read)
and elapsed milliseconds. Compare remaining hash totals plus snapshot
totals, normalized by workload; profile overhead still present. Unset
UC_GX_SNAPSHOTS to restore original hash path without rebuilding.
