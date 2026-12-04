# First renderer optimization experiment
Reference: owner completed a race using 5432cc3, sound enabled, offline
AEMS library, Classic keyboard profile. Prior owner report 30–50 FPS at
EFB scale 2, 15070 GX frames, 11514459 host draws, 81533213 display lists,
3607 EFB readbacks, 74 cached programs and no runtime shader links.

Opt-in UC_RENDERER_PERF=ON replaces pinned video.cpp with a build-local
copy. Shader keys use the same gx_shader_regs and byte representation,
with stack storage and heterogeneous unordered_map lookup. Owned keys
are inserted only on a miss. No changes to shaders, GPU state, frame
pacing, EFB contents, original game code or draw distance. Additional
WIIKIT_PERF timing reports EFB and texture-copy readback counts and
total milliseconds per approximately one-second reporting interval.
Existing vertex, texture, wait, draw and present measurements are
overlapping thread activity, not additive frame time.

Verified locally using original pinned WiiKit source from Drive ZIP:
Clang 17 C++20 -O3, 10000 randomized keys and map lookups identical,
one million cached lookups each 436.103 ms old / 256.814 ms new.
Synthetic microbenchmark, not a game FPS benchmark. Actual patched
video.cpp compiled as a CMake object with SDL headers and a local
OpenGL header forwarding shim. No actual Windows or in-game
performance validation in this change.

Use separate worktree/build if preserving baseline. Configure with
-DUC_RENDERER_PERF=ON, then enable WIIKIT_PERF=1 when launching.
Compare same race at --scale 1 and --scale 2 with warmed shader cache.
Keep audio enabled, same control mode, same game settings; no capture
or verbose stack diagnostics. Turn profiling off for normal play.
Runtime supports --window WxH, --fullscreen, --aspect 16:9|4:3 and
--frames-ahead N; none changes the game-specific projection or LOD.
