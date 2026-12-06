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

## 2026-12-06: compact EFB CPU transfer with retained exact GPU snapshot

The owner profile in 6ce94e0 confirmed 3,000 depth-only access groups fitting in 8x8. Implement a deliberately conservative first-stage optimization rather than immediately using a tiny depth-only tile. Keep the existing native-grid gather compute shader and its complete 640x528 interleaved ARGB/float-depth SSBO. A depth first-peek hint within native bounds requests the contiguous full-width row range [max(0,y-7),min(528,y+8)). Any set of accesses with a bounding box at most eight rows high fits regardless of first-peek order, and any x or color access within those rows is available. Maximum initial CPU transfer is 15*640*8=76,800 bytes, versus 2,703,360 bytes (97.16% less, 35.2x smaller). Edge stripes can be smaller. The GPU still computes the full snapshot; blocking transfer and GPU completion remain. No measured speedup yet.

GX retains its existing mutex, rec_total invalidation, record submission, MMIO bounds checks and snapshot access semantics. The new internal Slice stores first row, row count and a monotonic renderer snapshot generation, with zero denoting a complete CPU snapshot. The existing video_efb_read API is preserved; new hint and expand wrappers use the original synchronous request queue/condition-variable/interrupt-polling path. The renderer publishes the slice and vectors together under rb_mx. On an unexpected valid access outside the stripe, transfer the complete already captured SSBO with no compute dispatch or live EFB read. A new readback generation invalidates the retained token. Intervening draws and XFB copies do not modify that buffer. Any missing generation or unrecoverable retained-buffer transfer error fails explicitly rather than returning potentially incorrect current-frame data. Existing serialization assumptions are retained; no new parallel readback callers introduced. Native scale 1, non-depth/invalid first hints, gather disabled, original UC_EFB_VERIFY enabled or unsupported compact setup take the existing full path. Initial compact GL errors disable the experiment and fall back before releasing the request. No game-specific code, sun visibility logic, VI scheduling or graphics settings changed.

Enable UC_EFB_COMPACT=1 together with UC_EFB_GATHER=1. Both renderer and GX generated hooks are compiled only with UC_RENDERER_PERF=ON, UC_GX_FASTPATH=ON, UC_EFB_GATHER=ON. Default is unchanged. For first Windows test use UC_EFB_COMPACT_VERIFY=1: after every compact capture, compare the full stripe's converted ARGB and depth values to the original scaled glReadPixels reference, sampled at the identical native coordinates. Retain the full CPU reference until the next generation for checking any expansion. A mismatch disables compact and gather and uses the already captured reference. Expansion mismatch/error in verify mode uses that retained reference; nonverify unrecoverable expansion errors are fatal (never resample a later EFB). Verification includes expensive full scaled readbacks and must not be used for performance comparison. Unset UC_EFB_VERIFY (older full-gather check) to permit compact mode. Cumulative UC_EFB_COMPACT captures/expansions/bytes/verified/verify reports first success, every 120 successes and first four/every 120 expansions; bytes counts successful compact and expansion payloads, excluding verification reads and failed initial attempts. Existing sync stats count compact capture or expansion service/transfer/conversion; in verify mode total service includes expensive reference work.

Validation:
- Exact committed pc_efb_slice.h (58b175dcc06777317090107c37993c1aefd31cfa), test_pc_efb_slice.cpp (394597900bf1f43c208ac2287096148dd171d9e7), pc_efb_compact.h (cb1912f6fcdc64877ba5268ef3a5a8cf9b65cbad), renderer/GX hooks fc0b9b3aff0830873a6b62b0ae62f4b828e7f536 / 7828d107525a25b5e718d0a52da03310a5e76206 matched tested sources. Standalone Clang C++17 -Wall -Wextra -Werror ASan/UBSan nonrecovering passed all 528 possible first rows, boundary and index checks, hint eligibility, full-vs-stripe conversion and mismatch detection.
- Actual CMake hook fixture transforms renderer and GX, compiles and executes with a mock GL and two-thread queue, using identical compiler/sanitizer flags. Four modes (off, compact, compact+verify, old full verify) passed; compact initial max bytes, cached in-stripe depth/color, outside-stripe expansion after changing live EFB, no redispatch, invalid sample, next generation, non-depth full path, forced capture GL error, forced verification mismatch and stale generation rejection. Exact fixture blobs 47696dfeb1107f166892ed0b1371a805d7be81c9 / 96add5c48fb549cab1d5acf6ecf91117674d350a / 6b0fa5189949ec766a8b2b8f266b34a1f9a84bb8.
- Actual existing compute shader executed in surfaceless EGL OpenGL 4.5 core Mesa 25.0.7-2, using RGBA8 and DEPTH_COMPONENT32F textures matching pinned renderer formats. At scales 2,3,4, five stripe positions (0,1,7,123,527) matched actual scaled glReadPixels ARGB and raw float-depth bits exactly; after mutating both live textures, full retained SSBO still matched the captured original reference. No GL errors. Reproducible Linux diagnostic test_pc_efb_compact_gl.py (9dfb9c28f02f3c1aa4ade8bbc93a6dc60f90570a) extracts existing GLSL from efb_gather.h. This is a real GL data-equivalence test, not a full WiiKit build or NVIDIA timing benchmark.
- Verified eight renderer and four GX rewrite anchors against pinned sources after previous gather, presentation, sync and peek patch transformations. Full Windows compilation, original-game NVIDIA verification, and performance pending. Public Alpha 0.1 unchanged.

Reproduce in research/wiicompiled_undercover:
```sh
clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all test_pc_efb_slice.cpp -o /tmp/uc-slice-test
/tmp/uc-slice-test
cmake -DTEST_DIR=/tmp/uc-compact-hook -DCXX=clang++ -P test_pc_efb_compact_hook.cmake
python test_pc_efb_compact_gl.py
```

Owner Windows verification: rebuild integrated wiiboot target with existing three build options ON (nfs.exe branding unchanged). Set UC_EFB_GATHER=1, UC_EFB_COMPACT=1, UC_EFB_COMPACT_VERIFY=1, UC_SYNC_PROFILE=1, unset UC_EFB_VERIFY; launch -PerformanceLog. Drive where the sun is visible until at least UC_EFB_COMPACT captures=120 verified=120, ideally several reports. Watch for mismatch or GL error. No FPS comparison in verification mode. After verification, unset UC_EFB_COMPACT_VERIFY and repeat ordinary 3x EFB, queue 1, VSync off, matched quality settings for ~80 s. Compare producer/gather/convert, expansions, XFB copies and changed presentation rates to 6ce94e0. Unset UC_EFB_COMPACT to revert. Next decide whether the remaining GPU completion cost justifies a more compact shader or synchronization work; do not skip peeks or force latest XFB.

## 2026-12-06: NVIDIA compact readback verification passes

Owner supplied a Windows verification log for the compact readback experiment (revision 2a10d8a). RTX 4060 Laptop GPU, NVIDIA 621.24 OpenGL 4.5, 3x EFB, queue 1, VSync off, 16x AF, FXAA, trilinear, 2x scenery and traffic, corrected blur. UC_EFB_GATHER enabled with old full verify off. UC_EFB_COMPACT verify=1 reports 2,160 fully confirmed captures, 165,888,000 bytes, zero expansions. The terminal report is truncated after captures=2280 expansions=0 bytes=175104000 verified=2; do not infer the missing verification count. No mismatch, GL error or expansion reported. Each complete capture transferred 76,800 bytes (excluding full reference reads), matching expected stripe size. This establishes exact stripe equivalence with original scaled glReadPixels on the owner NVIDIA system during this run. Actual out-of-stripe expansion was not exercised; its existing synthetic and Mesa tests remain the evidence for that path.

After traffic initialization and omission of the first five complete sync intervals, 79 complete UC_SYNC_PERF intervals total 79.187305 seconds, 2065 producer/queue/gather/conversion events. Mean producer wait 9.664643 ms, queue residence 0.051549 ms, gather dispatch/barrier/blocking transfer 1.855904 ms, CPU conversion 0.004345 ms. Earlier full-gather profile means were 2.341935, 0.061068, 2.017379, 0.214650 ms respectively. Verification deliberately performs expensive full scaled reference readbacks, so total wait and FPS cannot be used to benchmark the optimization. Gather and conversion sub-timers suggest a reduced cost but workload and verify-path effects are not controlled. No performance claim until separate verification-off gameplay run. Next launch with UC_EFB_COMPACT=1, UC_EFB_GATHER=1, UC_SYNC_PROFILE=1, UC_EFB_COMPACT_VERIFY unset, UC_EFB_VERIFY unset and -PerformanceLog. No rebuild or runtime changes needed. Public Alpha unchanged.

## 2026-12-06: compact EFB verification-off gameplay benchmark

Owner supplied a separate Windows gameplay log for 2a10d8a with UC_EFB_COMPACT enabled and both verification paths off. Confirmed NVIDIA RTX 4060 Laptop GPU, OpenGL 4.5 NVIDIA 621.24, 3x EFB, 1920x1080 output, queue 1, VSync off, 16x AF, FXAA, trilinear, 2x scenery/traffic, corrected blur. Last complete cumulative compact report: 3,240 captures, zero expansions, 248,832,000 payload bytes (76,800 each); no reported compact GL error or mismatch. This is not a second value-equivalence test because verification is off. Previous verification run established exact stripe matches; runtime expansion still not exercised.

Join console-wrapped records, select complete matched renderer/presentation/sync/VI intervals after traffic initialization, discard first five complete intervals, same method as baseline. 79 complete intervals / 79.060595 s, 4,440 XFB copies, 4,730 successful swaps, 4,103 changed generations, 627 repeats, no failed/empty swaps or missing/fallback XFB selections. 497 older selections, nine coalesced retraces. 2,988 matched EFB producer/queue/service/gather/conversion events, zero copy-to-RAM reads. Counts reconcile. 

| Metric | Full gather (6ce94e0) | Compact (verify off) |
|---|---:|---:|
| XFB copies/s | 56.216 | 56.159 |
| Changed presentations/s | 51.065 | 51.897 |
| Successful swaps/s | 59.925 | 59.828 |
| Repeat fraction (%) | 14.78 | 13.26 |
| Effective copy interval ms | 17.79 | 17.81 |
| Frequent readback (>=0.8/copy) copies/s | 53.961 | 55.485 |
| Zero-readback intervals copies/s | 58.517 | 57.827 |
| Producer ms/request | 2.341935 | 2.025222 |
| Queue ms/request | 0.061068 | 0.049586 |
| Renderer service ms/request | 2.252976 | 1.954621 |
| Gather dispatch/barrier/blocking transfer ms/request | 2.017379 | 1.919182 |
| CPU conversion ms/request | 0.214650 | 0.004506 |
| Maximum producer wait ms | 14.195 | 9.549 |
| Maximum queue residence ms | 11.952 | 7.397 |

Compact totals: producer 6051.362 ms, queue 148.163 ms, service 5840.407 ms, gather 5734.515 ms, conversion 13.465 ms. 53 frequent-readback intervals, 23 zero-readback intervals; baseline 50 and 41 respectively. Different request frequency (0.673 vs 0.514 requests/copy), route/traffic/thermal variation and different sample duration prevent causal FPS claims or percentile-stall comparisons. Average producer wait fell 13.5%, conversion fell 97.9%, frequent-readback throughput rose 2.8%, overall throughput effectively unchanged. Total producer wait per copy actually rose from 1.204 to 1.363 ms because readbacks were more frequent in this run. The GPU timer still includes earlier queued rendering, so a smaller tile transfer alone is unlikely to remove most remaining delay; this is a hypothesis, not a pure GPU hardware time measurement. Keep compact opt-in pending wider mode/driver and expansion validation. Next prioritize exact GPU/CPU overlap and presentation scheduling investigation (without forcing latest XFB or changing guest timing), and native game-thread/texture sampling where no-readback intervals still miss 60. No runtime changes or public Alpha changes in this entry; no further baseline needed now.

## 2026-12-06: optional exact SMAA intermediate reuse and host pacing diagnostics

Previous selected gameplay intervals showed approximately 13–16% repeated XFB generations. SMAA initially resampled the XFB and executed all three passes on every presentation, including repeated generations. Implement an opt-in single-entry intermediate cache (UC_SMAA_REUSE=1; off by default). The render thread assigns t.uc_generation=cnt.frames after each XFB copy even without WIIKIT_PERF; pinned video.cpp has one XFB write path, and the texture override paths target decoded textures, not xfbs. Match nonzero generation, GL texture name, source width/height and output picture width/height; a texture name alone is not sufficient. Reuse existing resampled color and blending weights, skipping the initial linear blit, two clears and edge/weight draws. Always execute final neighborhood/brightness pass into the current window buffer; no extra target memory, no reliance on preserved backbuffer. Destination origin and brightness are final-pass inputs, not intermediate cache keys. Resize invalidates the cache, unknown generation never hits, changed generations including returning to an older generation recompute, failure invalidates and retains original fallback. No XFB selection, VI timing, swap count, guest behavior, shader math, compact EFB readback, or AA defaults changed. Original path remains available with UC_SMAA_REUSE unset or 0.

Under WIIKIT_PERF=1, UC_SMAA_PERF interval_ms/full/reused/enabled counts successful SMAA final passes; full means recomputed intermediates, reused means skipped intermediate work. No extra GPU synchronization. UC_PACING_PERF reports host steady-clock CPU swap call durations (all attempts), gaps between successful swap returns and gaps between changed nonzero XFB generations (successful returns only). Count, mean, max and >20/33.333333/50 ms buckets for both gap streams, call count/mean/max. Report interval reset preserves previous timing across interval boundaries. First sample has no gap, failed swap does not advance timeline, empty successful selection resets changed timeline. No extra waits or changes to swap scheduling. These timestamps are not actual GPU completion/compositor/monitor scanout; don't label them independent display FPS or input latency. New logs appear between UC_PRESENT_PERF and UC_SYNC_PERF; parser must allow UC_PACING_PERF and UC_SMAA_PERF in the matched reporting groups.

Validation:
- Exact committed pc_smaa_reuse.h f366f2884e32a229a609e5f86fba972ad0f72862, renderer 093873beb491c608cee568bc23d6774935cc7186, synthetic test 08a7fd1994219d16548daeeb18ccc11cb64dbe3f. Clang C++17 -Wall -Wextra -Werror ASan/UBSan nonrecovering passed 8 cases (cache off/on crossed with normal/link/fbo/draw). Confirmed draw/blit/clear counts, no extra allocations on same size, resize, same-name new generation, older generation, unknown generation, brightness/origin changes, state restoration, reporting reset, failure invalidation.
- Exact updated test_pc_smaa_gl.py bb080bb017509fe356c34e6ff40c65272bd26f63 passed real Mesa 25.0.7-2 EGL GL4.5 using same comment-stripped reference and original 1x area LUT subtexture (remaining rows zero-padded), complete search LUT as prior local tests. Existing image tests and 70/100/150 brightness passed; retained resampled color/weights produced pixel-identical final image versus full pass at all three levels. This tests the GL pass sequence, not a full native Windows build.
- Exact pacing helper 1f97656bb329c2141319b588fd054fd7d7febe34 and test 3b3f5ff1b188fcaa3765ddc9da0d0414b4bf4276 passed same sanitizer flags. Actual presentation CMake hook fixture PC host OFF/ON both passed, including unconditional generation tracking and no timing samples when profiling disabled. Hook blob 7a839f88a9c781fc87be41e2c4fa5dea9a1035e9, SMAA CMake 87fbdf68b046ff099a5ddf654fbe34f72c67868b, fixture f6e460fbca199338e32b1323c0275c9ea6d16c85 / 28f2691d9fc61f4555f1ff23dfd9293c5efd78aa. Verified anchors against pinned source with relevant EFB gather, FXAA, SMAA, presentation, sync and compact transformations in sequence. Full Windows compilation, driver-specific cache correctness/performance and actual presentation timing pending.
- Reproduce in this directory: clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all test_pc_frame_pacing.cpp -o /tmp/uc-pacing-test; /tmp/uc-pacing-test. Compile test_pc_smaa_renderer.cpp with same flags and run normal/link/fbo/draw with UC_SMAA_REUSE=0 and 1; run test_pc_present_hook.cmake with TEST_DIR and CXX; python test_pc_smaa_gl.py.

Owner: rebuild integrated wiiboot target. Use SMAA, 3x EFB, 1080p output, queue 1, VSync off, matched brightness/graphics settings, UC_EFB_GATHER=1, UC_EFB_COMPACT=1, UC_SYNC_PROFILE=1, both verification flags unset. Collect two 60–80s gameplay logs with -PerformanceLog, first UC_SMAA_REUSE=0 then 1 on the same route as closely as possible. Check UC_SMAA_REUSE enabled and UC_SMAA_PERF reused counts, look for stale images on resize/menu transitions. Compare fresh-frame gap buckets, swap call timing, producer wait and throughput; do not assume eliminating 13–16% of intermediate passes raises FPS by 13–16%. No actual performance improvement measured yet. No public Alpha changes. Next investigate producer/VI scheduling and synchronization using the new data.

## 2026-12-06: Windows SMAA reuse and pacing gameplay sample

Owner log for the reuse-enabled build: RTX 4060 Laptop GPU, NVIDIA GL 4.5, 3x EFB, 1080p output, brightness 100, SMAA High, AF16, trilinear, VSync off, queue 1, 2x scenery/traffic. UC_SMAA_REUSE enabled=1 and UC_SMAA applied confirm activation. Compact EFB remains enabled, verification off. Select reporting groups after UC_TRAFFIC_SPAWN applied; 112 groups found, one rejected for malformed queue_ms (qeue_ms in pasted text), discard first five warm-up groups. 106 valid groups, 106.08558 seconds. No deterministic replay or reuse-off SMAA control available.

| Metric | Compact FXAA previous run | Compact SMAA reuse |
|---|---:|---:|
| XFB copies/s | 56.159 | 56.634 |
| Changed presentations/s | 51.897 | 51.760 |
| Successful swaps/s | 59.828 | 59.735 |
| Repeats (%) | 13.26 | 13.35 |
| Frequent readback (>=0.8/copy) copies/s | 55.485 | 56.675 |
| Zero-readback intervals copies/s | 57.827 | 56.515 |
| Producer ms/request | 2.025222 | 2.032940 |
| Gather ms/request | 1.919182 | 1.925141 |

6008 XFB copies, 6337 swaps, 5491 changed, 846 repeats; all intervals match SMAA full/changed and reused/repeat exactly. No failed/empty swaps or missing/fallback selections. 756 older selections, 22 coalesced retraces. 846 hits avoid 1692 intermediate shader draws and 846 resampling blits; no measured isolated speedup. Last cumulative compact report 4800 captures, zero expansions, 368640000 bytes, verification off. 4654 matched producer/service requests, producer total 9461.305 ms, service 9118.626 ms, queue 271.779 ms, gather 8959.605 ms, conversion 19.787 ms; queue mean 0.058397 ms, conversion mean 0.004252 ms. Max producer wait 18.555 ms, queue max 17.069 ms. 82 frequent-readback intervals, 23 zero-readback intervals, one intermediate.

Weighted host swap-call mean 0.478 ms, max 2.242 ms; successful swap-return gap mean 16.741 ms, max 42.624 ms, 102/21/0 gaps above 20/33.333333/50 ms out of 6337. Changed-generation gap mean 19.318 ms, max 283.366 ms, 859/438/16 gaps above those thresholds out of 5491. Two large changed-generation gaps (250.475 and 283.366 ms) ended in zero-EFB-readback intervals with maximum swap gaps 26.804 and 30.774 ms respectively; the latter follows an interval with 42 copies, 60 swaps and 21 repeats. This is evidence of irregular fresh-frame delivery even while swapping continues, not proof of actual display scanout, a specific VI bug, or the absence of all GPU stalls. Need distinguish producer-side lack of copies from VI selecting an older generation and record queue timing. Do not force newest XFB or change guest timing without validating original semantics.

Reuse works in Windows gameplay as measured by counters; no new visual equivalence test or controlled same-AA reuse-off run supplied. Retain opt-in; prioritize VI/XFB producer timeline and frame scheduling rather than more AA changes. No runtime or public Alpha changes.

## 2026-12-06: VI ready-frame-first scheduling pilot and copy/selection timeline

Private original RX9E69 ELF SHA256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0 inspected. VIAdvanceFrame (8016fae4) calls eWaitDrawDone, conditionally eGetSunVisibility and VIWaitForRetrace, selects its original XFB, then calls eCopyDisp and VIFlipPages. eCopyDisp calls GXCopyDisp at 8016fbdc; VIFlipPages calls VISetNextFrameBuffer at 8016fa94 and VIFlush at 8016fab8, then switches the destination pointer. This confirms original page selection and timing are guest-managed. No translated guest function, guest VI register semantics, timing or GX ordering patched.

Pinned WiiKit video_run normally attempts a FIFO chunk before testing the retrace counter, and synchronous readbacks continue the loop without the normal post-chunk retrace check. Up to 16 chunks can be processed per iteration. The host tracks requested XFB address and retrace count atomically; the actual present function chooses the requested address or existing fallback. The prior 106-second Windows profile found 13.35% repeated generations, with fresh-generation gaps up to 283 ms even when swaps continued. It does not identify a single root cause.

Add UC_VI_READY_FIRST=1, off by default. Before popping a nonempty queue head, if a retrace is pending and the exact requested XFB is valid, has positive source dimensions and a nonzero generation strictly newer than the last successful presentation, stop draining and let the existing presentation block execute. Same/older generation, missing target and no pending retrace retain the original behavior. Never choose newest XFB instead of the guest-requested address, never bypass a pending GX operation to perform another GX operation, never synthesize retraces, never change the normal FIFO order or queue capacity. The queue head remains for the next iteration; the original address load and fallback in present are retained. The candidate address can change between the scheduling check and actual present, so the early decision is a hint, not a latched VI snapshot. A CPU-submitted XFB copy is not necessarily GPU-complete. This policy may defer an EFB readback the producer needs, or select a different generation than the original scheduling would have reached; measure tradeoffs rather than claim a gain. Last successful generation tracking works with profiling disabled. No behavior changes when off beyond diagnostics if enabled.

Under UC_SYNC_PROFILE=1 and WIIKIT_PERF, new UC_VI_TIMELINE per reporting interval:
- repeat_no_copy / repeat_new_copy classify successful repeated nonzero generations according to whether the cumulative render-thread XFB copy count changed since the preceding successful swap; sum should equal repeats. repeat_addr_changed is a subset, not an additional repeat class. First class does not distinguish game-thread from renderer starvation; second does not prove a VI bug.
- early_normal / early_readback count queued heads deferred for a pending presentation; readback_pending counts processed readback chunks after which a retrace was pending.
- copies, copy_gap_n, copy_gap_ms (total), copy_gap_max_ms and copy_gap_over33 measure host CPU timestamps just after XFB copy GL submission, not GPU completion. Preserve previous copy timestamp across reports.
- queue_n, queue_ms (total), queue_max_ms measure normal chunk enqueue-to-execution delay, not producer wait or readback queue time.
- selected_n, selected_age_ms (total), selected_age_max_ms measure copy-submission-to-selection age for valid presented candidates before swap, including repeats/fallback and potentially failed swaps. No monitor scanout measurements.

Validation: exact committed pc_vi_ready.h 3f2eae1267b6201c9d22de406b0884ac49ce068c and test_pc_vi_ready.cpp 457a02410935284920fe936a09697cdeea8686dc passed Clang C++17 -Wall -Wextra -Werror ASan/UBSan nonrecovering. State-machine cases include pending/not pending, enabled/off, missing/zero/same/older generation, failed/empty swap, repeat classification, interval boundary and queue/selection counters. Actual CMake hook fixture off/on both passed with same sanitizer flags: normal FIFO head producing needed copy, exact fresh target with unrelated work queued, deferred readback, missing target, failure and profiling disabled. Exact pc_vi_ready.cmake 6569fef199121c015048383aee7cb592eca85daa, test_pc_vi_ready_hook.cpp.in 7ac3bed66b69a373a966475f70687c1f01e7fd3f, test_pc_vi_ready_hook.cmake 0a947b4ed454260665b05a773716c264355527bb. All 12 anchors checked against pinned video.cpp with relevant preceding renderer/readback/FXAA/SMAA/presentation/sync transformations, with and without compact EFB hook. Integrated in renderer_perf.cmake 89072e4a962ab74c957d31f7076dfd64598ec36d. No full Windows build or actual performance test yet.

Reproduce in research/wiicompiled_undercover:
```sh
clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all test_pc_vi_ready.cpp -o /tmp/uc-vi-ready-test
/tmp/uc-vi-ready-test
cmake -DTEST_DIR=/tmp/uc-vi-hook -DCXX=clang++ '-DSANITIZER_FLAGS=-fsanitize=address,undefined;-fno-sanitize-recover=all' -P test_pc_vi_ready_hook.cmake
```
Owner: rebuild, keep prior 3x EFB, 1080p, queue 1, VSync off, SMAA High and UC_SMAA_REUSE=1, UC_EFB_GATHER=1, UC_EFB_COMPACT=1, UC_SYNC_PROFILE=1, verification flags unset. Enable UC_VI_READY_FIRST=1 and -PerformanceLog. Drive 60–80s; compare pacing and synchronization with prior reuse run, inspect repeats classification and early decisions. For controlled comparison use same build and route with UC_VI_READY_FIRST=0 (new diagnostics still available). If fresh-frame gaps, queue/producer waits or visual timing regress, turn off. Public Alpha unchanged.

## 2026-12-06: Windows VI ready-first pilot results

Owner log Pasted text(20261206-160308).txt confirms UC_VI_READY_FIRST enabled=1, SMAA reuse, 3x EFB, 1080p output, brightness 100, AF16, trilinear, VSync off, queue 1, 2x scenery/traffic, compact gather enabled and verification off. Select groups after UC_TRAFFIC_SPAWN applied; 108 groups, reject three (misspelled selectd_age_ms, missing UC_PRESENT_PERF, truncated final UC_VI_TIMELINE), discard first five valid warm-up groups. 100 complete groups, 100.082819 s. No matched route or policy-off control on this build. All selected groups agree on copy counts, full/reused SMAA and changed/repeated selections.

| Metric | Prior compact SMAA reuse | Ready-first |
|---|---:|---:|
| XFB copies/s | 56.634 | 56.144 |
| Changed presentations/s | 51.760 | 51.258 |
| Successful swaps/s | 59.735 | 59.291 |
| Repeats (%) | 13.35 | 13.55 |
| Frequent readback (>=0.8/copy) copies/s | 56.675 | 54.562 |
| Zero-readback intervals copies/s | 56.515 | 58.004 |
| Producer ms/request | 2.032940 | 1.985539 |
| Fresh gap mean/max ms | 19.318 / 283.366 | 19.513 / 58.017 |
| Swap gap mean/max ms | 16.741 / 42.624 | 16.866 / 55.982 |

5619 copies, 5934 successful swaps, 5130 changed, 804 repeats, no failed/empty swaps or missing/fallback selections. SMAA reused 804 (1608 draws and 804 blits avoided). 559 older selections, 65 coalesced retraces vs 22 previously. (5934+65)/100.082819 = 59.940 retrace events/s reconstructed from swap and coalescence counts; prior (6337+22)/106.08558 = 59.943/s. Both near nominal NTSC 59.94, so no evidence of gross host VI clock frequency deficit in these samples. Coalescence is downstream of event generation. Swap-call mean 0.473 ms, max 3.539. Swap gaps >20/33.333333/50 ms 101/64/1; changed gaps 856/475/22. Previous fresh gaps >33/50 438/16 out of 5491, so long-gap incidence did not improve despite much lower observed maximum. Not a causal performance comparison.

Timeline: 319 repeat_no_copy (39.68%), 485 repeat_new_copy (60.32%), 0 repeat_addr_changed. In 52 frequent-readback intervals 243/441 repeats had no copy, 198 had new copies. In 44 zero-readback intervals 63/327 had no copy, 264 had new copies. No-copy can originate in producer or renderer; new-copy means some XFB copy occurred but not necessarily an eligible completed copy at the requested address. 301 normal and four readback heads deferred; 438 readbacks finished while retrace pending. Copy gaps total 100072.249 ms / 5619 = 17.810 ms mean, maximum 55.378 ms, 78 over 33.333333 ms. Normal chunk enqueue-to-execute 13962.092 ms / 63269 = 0.221 ms mean, max 39.069 ms. Selected age 83921.739 ms / 5934 = 14.143 ms mean, max 57.472 ms; not end-to-end latency. 2932 matched EFB requests, service 5583.888 ms, producer 5821.600 ms, readback queue 179.219 ms, gather 5471.982 ms, conversion 12.923 ms. Producer max 26.108 ms and readback queue max 24.934 ms; no claim that each tail is caused by early scheduling. 52 frequent, 44 zero, 4 intermediate intervals.

Decision: keep ready-first off by default and recommend UC_VI_READY_FIRST=0 for routine development, while retaining opt-in and timeline diagnostics. No isolated speedup, average cadence or tail-frequency benefit established. Next investigate exact guest-requested XFB address and generation correlation (TFBL writes and completed render-thread XFB copies, VI event and guest handler ordering). Pinned runtime os.cpp clock_main already schedules hw_vi_retrace from hw_vi_field_period with Windows timeBeginPeriod(1), so do not simply raise VI rate, force newest XFB or modify guest timing. Focus on addressing missed/older selection with existing semantics and optimizing producer/renderer hot paths. No runtime or public Alpha changes.

## 2026-12-06: exact VI page-selection event correlation

After the ready-first trial, leave UC_VI_READY_FIRST=0 for routine development. Reopened pinned WiiKit hw.cpp/video.cpp and inspected the private ELF (SHA256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0). Original VISetNextFrameBuffer at 805369d8 prepares the framebuffer registers, VIFlush at 805368c4 stages dirty register changes, and __VIRetraceHandler at 80534804 conditionally applies the staged halfwords through the MMIO store at 80534a78, updates the current framebuffer state and wakes waiters at 80534d50. Pinned host hw_vi_retrace holds g_hw while raising the interrupt and calling video_retrace, which increments the render retrace counter and signals the renderer. The guest handler cannot finish the subsequent MMIO writes while that hardware lock is held. Renderer present independently loads xfb_addr; vi_write publishes the decoded TFBL address on either halfword write. This makes presentation before the intended address update (or between halfwords) plausible, not established as the cause of the owner sample's 485 repeat-with-new-copy events. Guest flush conditions, field timing, and copy completion still matter. Do not force last_xfb, latch arbitrarily at retrace, or alter interrupt order without actual correlation.

New opt-in UC_VI_TRACE_FILE=<path> creates/truncates a CSV when renderer setup finishes, before warm_start. No change to scheduling or actual address/counter operations. Recorder serializes observed TFBL address stores, retrace increments and actual address selection loads with a short mutex while tracing is active. Render-thread copy records include destination and generation after CPU GL submission, not GPU completion. Swap records include the selection sequence, chosen physical address, generation, latest copy counter and SDL success. Rows carry increasing event sequence and relative steady-clock nanoseconds. Select.other is the consumed retrace count, select.retrace is the latest counter at the selection load; request.other is the preceding address. Copy/swap retrace fields are counter samples at hook entry, not atomic clock-thread snapshots. Both raw TFBL halfword updates appear as request events; intermediate addresses are not proof of actual complete guest page switches. No change to fallback selection. Two reserved 8192-event buffers permit batching on the renderer once per title/report interval and final normal window exit; no file I/O under trace mutex or on producer/clock threads. Excess events are dropped and logged; sequence gaps identify loss (check console for dropped events at end too). Trace disabled unless path explicitly supplied and opened successfully; file/header/write failure logs disable tracing rather than changing the presentation policy. The file grows during capture; choose a fresh path, close normally, and do not leave tracing on in routine play. Abrupt termination may omit the last batch. Trace timestamps and periodic disk writes can perturb pacing, so not a speed benchmark. No game assets or translated code logged.

Offline analyze_vi_trace.py rejects sequence gaps, out-of-order time and malformed rows, reconstructs the per-address available copy generations and matches swaps to selection IDs. It classifies repeats with/without intervening copies and counts a conservative late-ready candidate when a repeat with new copies has a later final observed TFBL update in the same retrace, to a different address with a newer generation already recorded before selection. Requires select.other == select.retrace. This is correlation only: it does not prove a later address should have been presented at that retrace. Use time range flags to exclude movies/menus if known. Missing final trace tail, trace start/stop edges, field behavior and GPU completion limit inference.

Validation:
- Exact pc_vi_trace.h 741f451a5683c77e3ab7f202031f947e04efedcc and test_pc_vi_trace.cpp 5c53194252c3813dcf4b5a3a537f804bcf7c1e31 passed Clang C++17 -Wall -Wextra -Werror ASan/UBSan, including disabled path, ordering, two concurrent writers, exact overflow count and stop.
- Actual generated CMake hook fixture trace off/on passed under the same flags (pc_vi_trace.cmake 46ae23e40d75f9026f29a4237fb11d2a723f26f5; fixture 7df701cdeff253f67057da366de0e0a35dacccc2 and 31be9a3a39a62f07aa3953b1574c404eef19c72a). Twelve anchors verified on pinned video.cpp with preceding relevant gather/FXAA/SMAA/presentation/sync/ready-first transformations, both with and without compact EFB. Integrated renderer_perf.cmake 9e9eafc4a496e91b593d263ea8af7a3641872fb9.
- Exact analyzer 71de5557ffb48f33fff9eac2a827a03fa82da12f tested on fixture CSV: 12 events, 3 successful swaps, 2 changed, 1 repeated with new copy and 1 late-ready candidate. Synthetic, not evidence that the actual game has the race.
- No full Windows build or actual game trace yet. Reproduce in this directory with clang++ -std=c++17 -Wall -Wextra -Werror -pthread -fsanitize=address,undefined -fno-sanitize-recover=all test_pc_vi_trace.cpp -o /tmp/uc-vi-trace-test; /tmp/uc-vi-trace-test. Then cmake -DTEST_DIR=/tmp/uc-vi-trace-hook -DCXX=clang++ '-DSANITIZER_FLAGS=-fsanitize=address,undefined;-fno-sanitize-recover=all' -P test_pc_vi_trace_hook.cmake; python analyze_vi_trace.py /tmp/uc-vi-trace-hook/trace.csv.

Owner: rebuild, preserve 3x EFB, 1080p, SMAA, queue 1, VSync off, UC_EFB_GATHER=1, UC_EFB_COMPACT=1, UC_SMAA_REUSE=1, UC_SYNC_PROFILE=1, UC_VI_READY_FIRST=0, both verify flags unset. Set UC_VI_TRACE_FILE=C:/UC-private/vi-trace.csv, launch -PerformanceLog, drive 30–45s after free roam starts and close normally. Send the actual CSV file plus the console log if possible. Check UC_VI_TRACE enabled path and no dropped/write failures. Unset UC_VI_TRACE_FILE afterwards. This is a focused causality capture, not another resolution or queue benchmark. No speedup claimed, public Alpha unchanged.

## 2026-12-06: Windows VI event trace and microstutter report

Owner reports perceptible microstutters, possibly during loading. Supplied console Pasted text(20261206-163233).txt and vi-trace.csv. Ready-first off, SMAA reuse on, 3x EFB, 1080p, AF16, trilinear, brightness 100, VSync off, queue 1, compact gather, trace enabled. No trace drop/write warnings in supplied console. CSV 62,968 events through 141.736s (21,622 copy, 16,108 request, 8,496 retrace, 8,371 select and 8,371 swap), consecutive sequence and nondecreasing timestamps. Console contains 128 complete report groups through 128.102s; CSV continues beyond console tail. Select console groups after traffic spawn and omit first five warm-up groups: 93 groups over 93.075568s. Cumulative report intervals map approximately to CSV 35.025934–128.101502s; not exact shared clock origin (one changed/repeat difference), so do not equate every event with a console interval.

Console 5,257 copies (56.481/s), 5,528 swaps, 4,771 changed (51.259/s), 757 repeats (13.694%), 481 repeat_new_copy. 439 changed gaps >33.333333ms, 17 >50ms, maximum 74.097ms. 2,980 producer requests, mean wait 1.989114ms, max 19.068ms. Zero-readback intervals: 35.032641s, 58.745 copies/s, 52.266 changed/s, 247 repeats, five >50ms gaps (including overall 74.097ms max, with normal queue max 64.047ms). Frequent readback >=0.8/copy: 53.039809s, 54.978 copies/s, 50.566 changed/s, 472 repeats, eleven >50ms gaps. Different scenes, not a causal A/B comparison. Probe waits can consume frame budget, but stalls also occur with no probes. Trace/disk flush and verbose debug output are possible confounders; no resource streaming timings yet. One-time hero art probe is distinct from repeated EFB depth probes.

CSV approximate selected range: 5,528 swaps, 4,770 changed, 758 repeats, 276 repeat_no_copy, 482 repeat_new_copy. Conservative correlation defined in analyze_vi_trace.py identifies 481 of 482 repeat_new_copy events with a later final request in the same retrace selecting a different address whose newer copy had already been recorded before selection. Median selection-to-final-request 0.0167ms (16.7us), max 2.0139ms. Including no-copy repeats, 502 of 758 satisfy the late-ready condition. Strong evidence of a host selection ordering problem, not proof that all later requests should have been presented at that retrace. Need preserve guest VI flush/field semantics and never force latest XFB. Investigate explicit guest handler commit boundary; no arbitrary sleep as final fix. This can account for a substantial share of repeated generations, not all long stalls. Separate future streaming investigation: instrument disc reads/decompression/texture uploads/asset activation and compare frame gaps with logging disabled/enabled, before changing resource formats or prefetching. No runtime change or new public build in this analysis.

## 2026-12-06: ordinary gameplay diagnostic cleanup

Owner reported smoother gameplay after unsetting VI trace and performance/sync profiling; supplied normal-launch console Pasted text(20261206-164805).txt. Confirms 3x EFB, 1080p SMAA reuse, AF16/trilinear, 2x scenery/traffic, 3,600 compact captures and no expansions/verification. Heavy profiling records absent, but vehicle initialization/traffic/tire surveys, 24 blur quad samples, periodic compact capture records, and explicitly enabled EA Trax trace/unified pilot still present. No quantitative clean-run FPS claim: no pacing counters. Workload, route, and tracing effects not isolated.

Quiet ordinary play:
- pc_car_lod.h now gates regular initialization log budgets, traffic diagnostic surveys (up to 90 slots x 3 models), known tire status and player render diagnostics via UC_PC_CAR_LOD_TRACE=1 or explicit Mode::trace. Required model coverage/availability checks, LOD selections, range writes, tire selection and independent slot/AI/pilot research diagnostics retain their existing behavior. Explicit research modes can enable regular detail diagnostics using the new flag. No caching of live model validity added.
- pc_blur_coverage.h retains default extend, first mode/applied status and all correction/restore logic. Detailed gate/reject/quad diagnostics require UC_PC_BLUR_TRACE=1 or explicit trace mode. No changes to the effect or UVs.
- pc_efb_compact.h retains first capture/expansion reports, errors, verification reports and all snapshot logic. Repeated capture/expansion reports require active sync profiling or compact verification. No change to transfer size, EFB peek behavior, or retained generation.
- Correct prior shell advice: EA Trax diagnostics already use UC_PC_EATRAX_TRACE (not UC_EATRAX_TRACE). Unset the correct variable for normal gameplay. UC_PC_EATRAX_UNIFIED is a separate playlist behavior pilot, not a tracing switch; no change to music policy. Hero livery selection remains unchanged, even though its legacy message contains PROBE. Other explicitly requested research probes and error logs preserved.

Validation: exact blur header blob 86c99d73c2dcec347a8597dd24667cff4a507cee passes existing test_pc_blur_coverage.cpp under Clang C++17 -Wall -Wextra -Werror ASan/UBSan, extend/trace/original crossed with UC_PC_BLUR_TRACE=0/1. Explicit Mode::trace fixture produces its intentional single quad report even when global trace is off; all normal extension checks pass in both cases. Exact compact header blob 5e5e8179d011145673d0cfddc783ce0f715caf9f and modified actual hook fixture 0afffaae3a3178694848c771ecdef6fc0cd65801 / cddcc34825b588fad6a60fb82640ea2f0c8a3f16 pass eight configurations (compact/verify/full-verify crossed with mock sync off/on) under ASan/UBSan; verify first capture/expansion and 120th capture log count, same sample and expansion results. Car header ac6bbde44622777f6550a9d592ba6739269a8caf edited using unique exact anchors. Added test_pc_quiet_car_lod.cpp checking no diagnostic slot reads for distant cars with trace disabled, 270 first-survey reads enabled, identical selections, and required near-LOD model checks retained. Full car test not executed locally because the complete private development tree and its dependent headers are not mounted; connector provides source inspection, not compilation. Windows integration pending. No new frame scheduling or actual performance improvement claimed. Public Alpha unchanged.

Owner rebuild; retain existing graphics settings and compact/reuse switches, ready-first off, trace/verify/sync/performance unset, UC_PC_CAR_LOD_TRACE and UC_PC_BLUR_TRACE unset. Launch normally. The next code task remains synchronization at the guest retrace handler's commit boundary, with streaming profiling only if needed. After fixes are qualified, compare clean-build settings with matched scene/route and repeated short samples, separating internal EFB scale, output resolution, AA (off/FXAA/SMAA), filtering, vehicle detail and scenery/traffic settings; compare fresh generation cadence and frame-time tails, not just XFB throughput. Use low-overhead aggregate reporting for benchmark, no per-event CSV or verification. Do not select defaults based solely on uncontrolled route comparisons.
