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

## 2026-12-06: owner scale 1–4 comparison with enhanced graphics

Owner supplied four Windows logs for revision 5d57cbf. RTX 4060 Laptop GPU, OpenGL 4.5 NVIDIA 621.24, 1920x1080 output, VSync off, 16x AF, FXAA, trilinear filtering, 2x scenery and traffic, corrected blur. Launcher screenshot shows fullscreen and one queued frame (not independently logged per run). No new runtime change in this entry.

Selection: match complete perf, UC_RENDER_PERF and UC_PRESENT_PERF intervals after UC_TRAFFIC_SPAWN applied; discard first five complete intervals after that marker. Include subsequent complete intervals through log end; no separate route or pause timestamps, so this is a post-initialization gameplay proxy, not a deterministic benchmark. Ignore truncated final intervals and startup/movie copy bursts. Aggregate counts over actual elapsed seconds, frame-weight rounded per-frame timing reports. No owner raw logs or proprietary data committed.

| Metric | 1x | 2x | 3x | 4x |
|---|---:|---:|---:|---:|
| Complete intervals | 84 | 81 | 77 | 77 |
| Seconds | 84.06 | 81.06 | 77.07 | 77.08 |
| XFB copies/s | 55.29 | 56.54 | 56.25 | 54.63 |
| Changed presentations/s | 51.47 | 51.93 | 52.16 | 50.74 |
| Successful swaps/s | 59.94 | 59.93 | 59.95 | 59.93 |
| Repeated swaps (%) | 14.1 | 13.3 | 13.0 | 15.3 |
| Effective copy interval ms | 18.09 | 17.69 | 17.78 | 18.30 |
| Vertex ms/copy | 2.06 | 2.01 | 1.99 | 2.02 |
| Texture ms/copy | 2.82 | 2.82 | 2.71 | 2.78 |
| Renderer ms/copy | 3.07 | 2.99 | 2.95 | 3.01 |
| Present ms/copy | 0.56 | 0.55 | 0.54 | 0.57 |
| EFB ms/request | 2.206 | 1.806 | 2.293 | 2.854 |
| EFB ms/copy | 1.519 | 1.102 | 1.512 | 1.914 |
| Frequent readback (>=0.8/copy) copies/s | 54.11 | 55.23 | 55.31 | 52.95 |
| Zero-readback intervals copies/s | 58.09 | 58.74 | 57.86 | 58.39 |

No failed swaps in complete records, no copy-to-RAM readback requests in selected intervals. Presentation accounting and matching XFB counts reconcile for all selected records. At 2x vs 4x, 4x pixel count and only 3.4% lower copy throughput. At 3x about 0.5% lower throughput than 2x. Scene and thermal variation not controlled, so no evidence that 2x is intrinsically faster than 1x. EFB readback cost is a meaningful candidate, but synchronous readback timing includes queued GPU work and cannot be treated as exclusively transfer overhead. Other CPU/renderer work overlaps; do not sum these times into a critical path. No-readback intervals can still fall short of 60. Changed generations are not monitor-level displayed FPS; approximately 60 swaps/s with fewer changed generations warrants producer/VI scheduling investigation. Existing window title copy counter is misleading during movie bursts. Do not remove pacing or skip readbacks to improve counters. Next isolate one factor at a time (queue depth 1 vs 2, graphics options held fixed; EFB request and wait breakdown, producer/VI cadence; texture hash and generated CPU sampling). Use an external presentation capture for independent frame pacing evidence. No new code or public Alpha changes.

## 2026-12-06: 3x EFB queue-depth follow-up

Owner supplied a follow-up log for the requested 3x, two queued frames configuration. The log confirms 1920x1584 EFB, 1920x1080 output, swap interval 0, 16x AF, FXAA, trilinear, 2x scenery/traffic and enabled corrected blur; queue depth itself is not printed, so the comparison uses the owner-described setting. Same post-traffic-init selection as above (discard first five complete matched intervals, exclude incomplete final report).

| Metric | 3x queue 1 | 3x queue 2 |
|---|---:|---:|
| Complete intervals | 77 | 80 |
| Seconds | 77.07 | 80.05 |
| XFB copies/s | 56.25 | 55.65 |
| Changed presentations/s | 52.16 | 51.07 |
| Successful swaps/s | 59.95 | 59.82 |
| Repeated swaps (%) | 13.0 | 14.6 |
| Effective copy interval ms | 17.78 | 17.97 |
| Vertex ms/copy | 1.99 | 1.99 |
| Texture ms/copy | 2.71 | 2.83 |
| Renderer ms/copy | 2.95 | 2.95 |
| Present ms/copy | 0.54 | 0.55 |
| EFB ms/request | 2.293 | 2.363 |
| EFB ms/copy | 1.512 | 1.650 |
| Frequent readback (>=0.8/copy) copies/s | 55.31 | 54.72 |
| Zero-readback intervals copies/s | 57.86 | 57.95 |

Queue-2 selected records: 4455 copies, 4789 successful swaps, 4088 changed, 701 repeats, zero empty or failed swaps, zero copy-to-RAM requests. All matching interval counts and presentation accounting reconcile. Reported game-thread renderer queue wait rounds to 0.0 ms/copy throughout selected intervals; this does not exclude other synchronous wait paths. One-second copy throughput ranges 44.0–61.0. No measurable benefit from increasing queue depth in this sample; ~1.1% lower copy throughput and ~2.1% lower changed rate may reflect uncontrolled route/traffic/thermal variation rather than causal regression. Keep queue 1 as the working low-latency baseline; no need for deeper-queue tests unless new evidence of queue backpressure emerges. Prioritize instrumentation of synchronous EFB requests (producer wait, renderer service, GPU completion/readback) and VI/XFB selection cadence before optimizing. No runtime source, public release, or owner raw logs changed.
