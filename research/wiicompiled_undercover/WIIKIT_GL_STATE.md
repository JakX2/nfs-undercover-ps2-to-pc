# EFB gather Windows validation and draw-state cache

Owner Windows logs at 1d94ee1, scale 2, audio and snapshots enabled:
verification run reported exact matches at 1, 100, ..., 1900, no
mismatch or fallback, 1942 total readbacks, normal shutdown statistics.
Performance run enabled gather without verify, 2403 readbacks, mean
1.213165 ms/request. No mismatch is claimed for unverified output:
the second run does not compare the two implementations.

All comparisons below use post-AX-restart intervals with renderer work
>=5 ms/frame, the same filter for all runs. FPS = frames / elapsed time;
weighted activity times are not additive across threads.

| Build | Intervals | FPS | Texture ms/frame | Renderer ms/frame | EFB ms/request |
|---|---:|---:|---:|---:|---:|
| Initial shader lookup experiment | 145 | 39.702 | 7.981 | 7.644 | 4.584 |
| GX fastpath | 120 | 39.470 | 8.127 | 7.962 | 4.566 |
| Snapshots | 116 | 50.716 | 2.919 | 8.190 | 4.726 |
| Gather verification | 113 | 49.613 | 2.901 | 6.288 | 5.629 |
| Gather performance | 112 | 52.330 | 2.909 | 6.313 | 1.211 |

Frequent readbacks (>=0.9 per frame): snapshots 44.089 FPS (44
intervals), gather 49.745 FPS (45 intervals). No-readback intervals:
54.980 vs 53.849 FPS. Runs are unsynchronized; do not infer precise
causal FPS gains. Gather performance session compiled eight new
programs (one link 164.6 ms). Verification performs both paths and
is not a performance benchmark. Logs alone do not prove complete
visual correctness.

New UC_GL_STATE_CACHE=ON CMake option (requires UC_RENDERER_PERF).
Runtime UC_GL_STATE_CACHE=1 skips unchanged groups of OpenGL calls
in draw() and bind_textures(), not draws or uniform updates. Keys
include all relevant BP/XF values, scale, texture object name,
sampler object and program. Conservative full invalidation at
setup, EFB copy/clear, presentation and readback. Texture deletion
invalidates cached texture bindings even if a GL name is recycled.
Disabled when WIIKIT_GLDEBUG is set. UC_GL_STATE_PROFILE=1 reports
group checks/skips at shutdown, not individual GL command counts.
No change to texture contents, shader code, EFB gather, draw order,
game logic or graphics quality intended.

Validation: generated renderer object built with Clang 17 C++20
against SHA-256-pinned video.cpp, with gather and state-cache
options enabled and local SDL headers. Standalone test passed
2,300,000 randomized slot transitions, invalidation and disabled
mode checks, also ASan+UBSan. These model tests do not establish
actual GL framebuffer equivalence or Windows speedup.

Run with snapshots and gather enabled, UC_GL_STATE_CACHE=1,
UC_GL_STATE_PROFILE=1 and WIIKIT_PERF=1. Check rendering and send
shutdown group counts; unset UC_GL_STATE_CACHE to restore prior
state submissions without rebuilding.
