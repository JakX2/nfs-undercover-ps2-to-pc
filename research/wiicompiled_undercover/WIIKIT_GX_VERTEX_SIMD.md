# Optional SSE2 vertex component decoder

After Windows AVX2 texture comparison pilot, owner benchmark showed
25.32% lower standalone comparison time and approximately 0.65 ms
less texture processing per frame in manually driven A/B runs.
This independent experiment targets vertex work, not texture
validation, EFB or GPU synchronization.

UC_GX_VERTEX_SIMD=1 with existing UC_GX_FASTPATH build option selects
SSE2 for 2/3-component integer attributes (u8/s8/u16/s16). SSE2 is
baseline on x86-64; other architectures use scalar. No AVX2
requirement, compiler-wide ISA change or approximate math. All
attribute fetches, array indexing, vertex flags, colours, matrix
indices and float formats retain original behavior. Exact-width
loads and stores avoid reading/writing adjacent attributes.
Normal/binormal/tangent groups remain separate. Default disabled.
UC_GX_VERTEX_PROFILE=1 counts vertices and eligible vs other numeric
attribute groups, not colors or matrix indices. Counters aggregate per
draw, not per vertex. Shutdown log UC_GX_VERTEX_SIMD reports selected
mode and coverage; with profile off counts are zero.

Local actual Clang C++17 -O2 -Wall -Wextra -Werror and
-O1 ASan/UBSan builds of test_gx_vertex_simd.cpp passed 200000
bit-exact randomized attribute comparisons, including sizes, offsets,
all power-of-two scales 0..31, and fallback cases.
262144 signed 16-bit triples, indirect-call microbenchmark:
scalar 1.453/1.306/1.373 ms; SIMD 1.318/1.289/1.161 ms.
This is a small local isolated improvement, not a game prediction.
Sanitizer timing is not representative.
Tested SHA256 header b5cc663419a31aaf4731c5e000491188c7ccdf4e8d079d2371cf9589cb4520a1
test 6a9777e9619a7a87d30e70442e904a52ac2da9a32e9c13eba0403b16f47db7c0.
All eight exact patch anchors checked uniquely against pinned upstream
gx.cpp. Full composed CMake build and Windows game not yet tested.

Compare same binary and same route with UC_GX_VERTEX_SIMD=0 vs 1;
keep UC_GX_EXACT_AVX2=1 and existing graphics settings fixed.
Profile both runs if collecting coverage, disable profiler for
normal performance checks. For standalone run:
clang++ -std=c++17 -O2 test_gx_vertex_simd.cpp -o gx-vertex-test.exe
./gx-vertex-test.exe
If most groups are floats or single components, expect limited gains.
No proprietary game data committed. No change to write-watch safety.
