# Exact AVX2 snapshot comparison experiment

Current Windows write-watch phase 2 reported no observed false-clean
results, but does not establish quiescence of concurrent guest memory
writers. Do not skip comparisons based on that diagnostic. This
independent pilot preserves exact byte equality, even for large
textures. Both existing snapshot paths use the same helper, including
the write-watch exact callback. No changes to hash fallback, snapshot
save ordering, invalidation, texture decode, or memory allocation.

Runtime UC_GX_EXACT_AVX2=1 enables an equality-only AVX2 routine for
buffers >=4096 bytes on supported GCC/Clang x86 CPUs. The target
attribute confines AVX2 to the function, and the compiler runtime CPU
feature check gates dispatch (no global -mavx2). Other compilers and
CPUs use memcmp. Small buffers and tail bytes use memcmp. Unaligned
loads are bounded by the remaining 128 bytes and the reduction exits
early on any difference. Unset the variable to use baseline comparison.
No skip of clean texture memory and no new build option.

Actual local tests: Clang C++17 -Wall -Wextra -Werror, -O2 and
-O1 -fsanitize=address,undefined. Both passed 18,384 buffer cases
(each equal and mutated), covering offsets, tails and sizes through
256 KiB. CPU AMD EPYC 9V74, Linux. Optimized rotating 32 MiB total
working set, 20,000 comparisons of 128 KiB per trial:
baseline 109.638 / 111.380 / 103.689 ms,
AVX2 113.720 / 121.089 / 117.075 ms.
The custom path LOST on Linux in every trial. This is not a
demonstrated optimization. Windows CRT implementation and target
CPU differ, so retain as an explicit A/B experiment only. Do not
enable by default unless Windows results demonstrate benefit.
Local test covers helper, not full GX integration or Windows build.

Windows benchmark: after build, from this directory in CLANG64,
clang++ -std=c++17 -O2 -Wall -Wextra -Werror test_gx_exact_equal.cpp -o gx-equal-test.exe
./gx-equal-test.exe
Then compare matched in-game runs on same binary with
UC_GX_SNAPSHOTS=1, UC_GX_HASH_PROFILE=1, write-watch disabled,
UC_GX_EXACT_AVX2=0 vs 1. Keep all other renderer settings fixed.
Shutdown UC_GX_EXACT_AVX2 requested=1 supported=1 confirms availability;
UC_GX_SNAPSHOT kind=compare reports inclusive time. Compare time per
comparison and requested byte counts, not simply total session time.
If not faster, leave it off. Full Windows integration unverified.
