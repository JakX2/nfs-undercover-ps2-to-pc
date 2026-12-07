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
