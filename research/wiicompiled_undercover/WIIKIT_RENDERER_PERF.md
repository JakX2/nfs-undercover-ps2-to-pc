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

## 2026-12-06: EFB peek footprint, producer wait and VI diagnostics

Private original ELF SHA256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0 verified. Inspected original eGetSunVisibility (8016988C), eSampleZBuffer (80169844) and GXPeekZ (804F52C8). Direct unconditional branch scan over the entire .text found GXPeekZ called at 80169874 from eSampleZBuffer, that helper called at 801699F8 from eGetSunVisibility, and eGetSunVisibility called at 8016FB0C from VIAdvanceFrame. The sun routine loops over four possible views and samples an 8x8 grid for each active view, with bounds checked in eSampleZBuffer. This establishes a concrete candidate for the frequent readbacks, not proof that all runtime accesses originate there: indirect branches and other EFB MMIO accesses are not ruled out. No original code or binary was committed.

Pinned WiiKit gx_efb_peek caches a complete EFB snapshot until rec_total changes; first peek after a changed record submits the pending record and synchronously waits for renderer readback. At 3x, the existing gather retrieves 640*528*8 = 2,703,360 bytes (ARGB and float depth) regardless of actual peek footprint. One 8x8 depth region would contain 256 bytes of depth values; that transfer-size difference is not a forecast of speedup because GPU completion, command submission, scheduling and multiple view regions may dominate. Never skip or approximate these peeks: they influence sun visibility. A speculative region-only cache would be unsafe if subsequent accesses escape the predicted region after the underlying EFB changes. Establish actual footprint and call scope before implementing a restricted exact gather with a verified fallback.

New opt-in UC_SYNC_PROFILE=1 with WIIKIT_PERF enables:
- UC_SYNC_CONFIG frames_ahead / scale: records the actual runtime values, resolving the earlier queue ambiguity.
- UC_SYNC_PERF: completed producer request count/total/max latency (entry through return of video_efb_read), renderer dequeued EFB count/queue residence total/max (enqueue through start of service), gather transfer attempts and elapsed host time (compute dispatch + memory barrier + blocking buffer read, including previously queued GPU work), successful conversion count and time (CPU vector resize/deinterleave/depth conversion). Existing UC_RENDER_PERF still measures total service. At native scale or reference fallback, gather counts can be zero. Producer totals are protected by a separate mutex; queue and gather counters are render-thread-local. Count/sum/max tuples are coherent, but producer and renderer events can straddle reporting intervals; don't subtract single-interval unmatched totals or treat overlapping timings as additive. Producer measurement excludes GX record submission before video_efb_read.
- UC_VI_PERF: selection attempts, fallback to last XFB when requested address absent, missing both, found generation older than latest completed XFB, retraces coalesced by main loop. These are selection attempts before swap, not physical scanouts; older is not necessarily a bug, since the original game may select an older buffer intentionally.
- UC_EFB_PEEKS: aggregate every 120 completed GX snapshot access groups, count valid depth/color and invalid peeks, depth-only groups, bounding box fitting within 8x8, maximum valid peek count and bounding-box area. A group is finalized only at the next successful snapshot read; trailing partial group is not logged. The existing GX mutex serializes access; no data or invalidation policy changed.

Integrated after existing presentation patch in renderer_perf.cmake and after GX desync patch in gx_fastpath.cmake. Timing hooks in efb_gather.h use the same profiler flag. No additional GPU fence, readback, GL draw, interrupt, frame selection or timing policy change. No performance gain claimed; no public Alpha changes. Opt-in profiling has some overhead.

Validation: exact committed helper/test blobs 1adcb4e7c269f62b2d9cb446903c91646ed2d737 / 0aa7739d6399409cc7c89eb643d422c2609b38ed passed Clang C++17 -Wall -Wextra -Werror -pthread ASan/UBSan nonrecovering. Tested concurrent producer aggregation, reset, VI fallback/older/missing and retrace wrap, depth/color/invalid and 8x8/full-EFB footprint. Actual CMake patch fixtures compiled and ran with profile 0 and 1 for both renderer and GX (four executions), including a two-thread request/wakeup and identical returned sample data, 120 completed 64-depth-peek groups and exact report values. Exact patch blobs ebdc05f416d8ec2388d9467956db2d425c4973ee / 9ef106665217f0eddae39e3866a1bf0c4676c107 and fixture blobs 6067af2bc7db554d2e5100512f96316cd873a977 / e59bd6c195fb5fd18b4257a31530eb8d0e47be4d / 4936a26e7cb063b325de625bb54bc9a9476f8a3f matched local tests. Verified 11 renderer and 3 GX anchors unique against pinned upstream with previous readback and presentation transformations; inspected other patches for overlapping anchors. Actual gather timing additions reviewed, not run against real GPU or full runtime here. Full Windows compilation and live measurements pending.

Reproduce standalone and hook tests in research/wiicompiled_undercover:
```sh
clang++ -std=c++17 -Wall -Wextra -Werror -pthread test_pc_sync_stats.cpp -o /tmp/uc-sync-test
/tmp/uc-sync-test
cmake -DTEST_DIR=/tmp/uc-sync-hook -DCXX=clang++ -P test_pc_sync_hook.cmake
```

Owner: rebuild integrated target with existing UC_RENDERER_PERF, UC_GX_FASTPATH and UC_EFB_GATHER enabled. Launch with UC_SYNC_PROFILE=1 and -PerformanceLog (retain existing UC_EFB_GATHER=1). Use 3x EFB, one queued frame, VSync off, all current high-quality options. One ordinary free-roam run covering sunny roads and denser scenery suffices to investigate the synchronous path; no more scale or deeper queue comparisons needed. Collect UC_SYNC_CONFIG, UC_SYNC_PERF, UC_VI_PERF, UC_EFB_PEEKS and existing timing lines. Unset UC_SYNC_PROFILE for normal play. Next decide whether exact scoped depth gathering or VI scheduling is the highest-value optimization based on these measurements.

## 2026-12-06: owner synchronization profile confirms compact depth footprint

Owner supplied a Windows log for revision 7560412. Confirmed RTX 4060 Laptop GPU, OpenGL 4.5 NVIDIA 621.24, EFB scale 3, frames_ahead=1 (now directly logged), swap interval 0, 1920x1080 output, 16x AF, FXAA, trilinear, 2x scenery/traffic, corrected blur, and UC_EFB_GATHER enabled with verification off. New runtime diagnostic lines are present.

All 25 complete UC_EFB_PEEKS reports after traffic initialization (120 finalized snapshot groups each) total 3,000 groups, 191,456 valid depth peeks, zero color or invalid peeks, 3,000 depth-only groups, 3,000 groups whose bounding boxes fit within 8x8, maximum 64 valid peeks and maximum bounding-box area 64 pixels. This confirms the small depth footprint in this run. It does not prove first-peek position within the bounding box, all possible game modes, or an exact unique call-site identity; trailing unreported groups are excluded.

Selection for timings: restore console-wrapped tokens, match complete UC_RENDER_PERF / UC_PRESENT_PERF / UC_SYNC_PERF / UC_VI_PERF blocks after UC_TRAFFIC_SPAWN applied; omit the first five complete intervals as in earlier comparisons. Discard truncated terminal report. 97 complete intervals, 97.071789 s, 5,457 XFB copies, 5,817 successful swaps, 4,957 changed presentations, 860 repeats, no empty/failed swaps. 2,805 EFB requests for each of producer, queue, service, gather and conversion counters; no copy-to-RAM requests. Summed durations divided by matching counts:

| Measurement | Total ms | Mean ms/request |
|---|---:|---:|
| Game-thread end-to-end video_efb_read wait | 6569.129 | 2.341935 |
| Renderer queue residence | 171.297 | 0.061068 |
| Renderer EFB service | 6319.597 | 2.252976 |
| Gather dispatch/barrier/blocking transfer | 5658.749 | 2.017379 |
| CPU conversion | 602.094 | 0.214650 |

Maximum producer wait 14.195 ms; maximum queue residence 11.952 ms. Queue residence usually short, with occasional large stalls. The gather timer includes earlier GPU work and is not pure transfer cost. Timers overlap; do not sum them into frame cost. Mean producer time per XFB copy across all selected intervals is 1.204 ms. Copy throughput 56.216/s; changed presentations 51.065/s; successful swaps 59.925/s; repeats 14.78%. Frequent-readback intervals (>=0.8 requests/copy; 50 intervals) average 53.961 copies/s, zero-readback intervals (41) 58.517 copies/s. Workloads not controlled, so difference is correlation, not an isolated causal measurement. VI selection: 728 older-generation selections, zero fallback/missing, one coalesced retrace. Do not force latest XFB; older selection can be intentional and remains independently relevant to repeated presentations.

Next implementation direction: preserve exact snapshot semantics and all original GX peeks. Prototype GPU-resident immutable snapshot with compact depth region transfer (or contiguous row-stripe first as simpler implementation). Use first peek coordinates only as a hint, not proof of full extent. An out-of-region or color access must fetch from the same captured generation, never a later live EFB; keep original full reference route if setup/verification fails. Validate exact values, clipped boundaries, non-top-left first samples, multiple regions, color fallback, invalidation and queue ordering. Optional reference comparison before enabling by default. A single 8x8 depth tile is 256 bytes versus current 2,703,360-byte color+depth transfer, but GPU completion is still needed and no FPS gain is established. This entry is analysis/documentation only; no runtime modifications or public Alpha changes. No further baseline run needed before prototyping.
