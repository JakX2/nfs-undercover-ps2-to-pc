# Windows state-cache results and GX parser experiment

Owner log at 6410095: scale 2, state cache and EFB gather enabled,
25006 GX frames, 12931 presents, 13344044 host draws, 2210039007
GX commands, 101981329 guest draws, 93871123 display lists, 2436
readbacks. Normal shutdown statistics; zero runtime shader links.
124449726 / 130957938 checked state groups skipped (95.03%).
Counts represent groups, not individual GL calls.

Post-AX-restart renderer >=5 ms/frame filter: 116 intervals,
6157 frames / 116.104469 s = 53.030 FPS; texture 2.879 ms/frame,
renderer 6.456, vertex 1.935, present 0.053. EFB 1.385 ms/request
in selected intervals, 1.389 overall. Frequent readback subset
(>=0.9 per frame) 50.676 FPS; no readbacks 54.478 FPS.
Prior gather-only run 52.330 FPS / 6.313 renderer ms/frame.
Unmatched manual runs do not establish state-cache speedup.
Logs cannot establish pixel equivalence. Keep the cache optional.

UC_GX_PARSER_CACHE=ON CMake option requires UC_GX_FASTPATH=ON.
Runtime UC_GX_PARSER_CACHE=1 caches vertex descriptor/format and
stride by the seven CP register values actually used by the
original functions. Eight independent format slots. Guest indexed
attribute data, vertices, display-list payloads and matrix reads
are not cached. In display lists only, scan consecutive zero
opcodes at command boundaries using bounded word loads, preserving
the original command counter. No real command is omitted.
Runtime UC_GX_PARSER_PROFILE=1 reports format hits/misses and
zero bytes/runs at shutdown. Profiling adds overhead.

Validation: generated GX object compiled with Clang 17 C++20 Release
against pinned source, fastpath and snapshots enabled. Standalone
test includes actual generated translation unit, with linker dead
section removal, and compared original functions against cached
results for 1,600,000 checks across 100,000 randomized CP writes.
1,211,595 hits, 388,405 misses; 100,000 randomized zero-prefix
cases including unaligned and empty buffers. O2 and O1 ASan+UBSan
passed. Assertions enabled. This does not test the entire GX command
stream or native Windows gameplay. No measured game speedup yet.

Linux regression command (substitute generated file and runtime paths):
clang++ -std=c++20 -O2 -ffunction-sections -fdata-sections -Wl,--gc-sections -I/path/to/wiikit/runtime -I. '-DUC_GX_GENERATED="/path/to/uc_gx_fastpath.cpp"' test_gx_parser.cpp -o test_parser
UC_GX_PARSER_CACHE=1 UC_GX_PARSER_PROFILE=1 ./test_parser

Keep previous options for Windows test, add CMake -DUC_GX_PARSER_CACHE=ON
and launch with UC_GX_PARSER_CACHE=1 UC_GX_PARSER_PROFILE=1 WIIKIT_PERF=1.
Use same scale and race; close normally. Unset UC_GX_PARSER_CACHE to
restore original parsing without rebuild. Disable profiling for
normal play and controlled A/B comparisons.
