# Native link-time optimization pilot

Do not change scenery culling for the first release. Owner observed
localized pop-in at a few city locations. Original Wii parity remains
unverified. Return to performance and packaging.

UC_PC_LTO is a CMake cache string, default off. runtime applies CMake
IPO to wiikit_core, wiikit_hw, wiikit_stub, wiiboot, linkcheck; recomp
remains unchanged. all additionally applies IPO to recomp (all generated
game translation units), potentially a substantially larger rebuild.
Clang only, PC host required, Release or RelWithDebInfo. Uses CMake's
compiler-selected IPO flags, not forced global flags; Linux Clang 17
used ThinLTO. No fast-math, architecture target or guest behavior
changes intentionally made. No guarantee that LTO preserves behavior
in presence of existing undefined behavior or data races.

The compiler/linker support probe fails closed. CMP0138 NEW when
available makes the probe use caller CXX flags. Local Linux initial
probe with only CMAKE_EXE_LINKER_FLAGS=-fuse-ld=lld failed because the
probe used system ld and LLVMgold.so was absent. Repeated all three
modes with CMAKE_CXX_FLAGS=-fuse-ld=lld; all compiled and linked.
Do not copy this Linux override into a working CLANG64 configuration
without cause; native Windows toolchain probe still pending.

Synthetic fixture mirrors pinned WiiKit STATIC recomp, OBJECT runtime
libraries, and both executable consumers. Actual Linux Clang 17,
CMake 3.31.6, Ninja, LLD: all 6 CTest executions passed (2 per mode).
Verbose build had 0/7/8 -flto command lines for off/runtime/all.
Invalid mode and Debug single-config were rejected as expected.
Exact tested hook blob 5c7fb2ed0bf5d198112295a56bdf3701ff11353c.
Reproduce from this directory:
  cmake -S lto_fixture -B /tmp/uc-lto-fixture -G Ninja -DCMAKE_CXX_COMPILER=clang++ -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS=-fuse-ld=lld -DUC_PC_LTO=runtime
  cmake --build /tmp/uc-lto-fixture --verbose
  ctest --test-dir /tmp/uc-lto-fixture --output-on-failure
Repeat with off/all. Full translated Wii game and Windows build not
available here, so no performance gain or release readiness claimed.

Owner: save a known-working executable and CMakeCache.txt before
reconfiguring existing integrated build. Set UC_PC_LTO=runtime
and UC_PC_VISIBILITY_TRACE=OFF. Build wiiboot (may output nfs.exe).
Compare matched route/settings with known-working non-LTO binary.
Use AVX2 texture comparison, rectangle EFB, VI commit, SMAA reuse;
leave vertex SIMD and all diagnostic verification flags off. Runtime
LTO does not require regeneration of game sources. Test startup,
races, controls, audio, exit and save/load. If unsuccessful, restore
original executable and configure UC_PC_LTO=off before next build.
Only if stable and useful, optionally try all; leave PGO for later
if time is limited. Do not select release defaults from a synthetic
fixture or publish proprietary game-derived executable/assets.

## Owner Windows gameplay validation, 2026-12-07

Source: owner-private pasted console transcript 153804, containing both
runtime and all builds/runs. Clang 23.1.6, nfs.exe link succeeded
(23/23 runtime, 179/179 all). Both reached gameplay. Runtime shutdown
summary present; all session transcript ends during gameplay, so
normal exit and final AVX2 activation summary are not verified for all.
Same visible settings: RTX 4060 Laptop GPU, x3 EFB, 1920x1080 high SMAA,
16x AF trilinear, 16:9, 2x traffic/scenery, high vehicle detail,
frames ahead 1, vsync 1, VI commit, SMAA reuse, EFB gather/rect enabled.
AVX2 requested in inherited environment; vertex SIMD requested off.
No visibility trace records in either LTO session.

Method: complete perf/render/present/sync/VI commit intervals after
traffic spawn, 20-80 rendered frames and vertex/texture >=1 ms.
Fresh FPS = sum changed / sum interval seconds; repeat percentage =
sum repeats / sum swaps; CPU/renderer ms weighted by rendered frames;
GPU gather ms per gather request. This is a gameplay proxy, not a
deterministic replay.

| Metric | Runtime | All |
|---|---:|---:|
| Intervals | 191 | 109 |
| Seconds | 191.166 | 109.105 |
| Fresh frames | 11236 | 6497 |
| Fresh FPS | 58.7761 | 59.5480 |
| Repeats | 223 | 43 |
| Repeat percent | 1.9461 | 0.6575 |
| Vertex ms | 1.7928 | 1.6876 |
| Texture ms | 2.2416 | 2.2548 |
| Renderer ms | 3.0808 | 3.0553 |
| EFB requests | 1099 | 1205 |
| GPU gather ms/request | 1.9430 | 2.0051 |
| VI timeouts | 0 | 0 |

Frequent-EFB subset (>=40 requests/interval): runtime 16 intervals,
58.705 FPS, 2.0833% repeats, 1.6154 ms vertex; all 19 intervals,
59.0529 FPS, 1.4912% repeats, 1.5343 ms vertex.
Zero-EFB subset: runtime 164 intervals, 58.7278 FPS, 2.0325% repeats,
1.8195 ms vertex; all 83 intervals, 59.7490 FPS, 0.3213% repeats,
1.7051 ms vertex.

Full LTO leads these runs, but different routes, workload and
durations confound causal attribution. Both are near the vsync cap.
Keep runtime binary as fallback; full LTO is a provisional candidate,
not final default until matched driving and normal shutdown tests.
No raw owner log or proprietary game files included.
