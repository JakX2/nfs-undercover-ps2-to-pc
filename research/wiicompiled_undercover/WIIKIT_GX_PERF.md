# Windows resolution comparison and GX fast path

Owner logs at 575e3ab, RTX 4060 laptop, warmed shader cache, audio and
Classic controls enabled. Select contiguous intervals after AX restart
with texture work >= 4 ms/frame (heuristic gameplay proxy; race boundaries
not marked). Aggregate frames / actual interval seconds; other times are
frame-weighted, not additive across threads.

| Metric | scale 1 | scale 2 |
|---|---:|---:|
| intervals | 148 | 151 |
| FPS | 42.845 | 40.241 |
| texture ms/frame | 7.322 | 7.886 |
| vertex ms/frame | 1.730 | 1.814 |
| renderer ms/frame | 7.184 | 7.486 |
| EFB ms/request | 2.063 | 4.584 |
| frequent readback intervals (>=0.9 per frame) FPS | 38.450 | 33.930 |
| no-readback intervals FPS | 44.847 | 42.714 |

Runs were manually driven, not synchronized. Scale 2 log lacks final
summary; do not infer normal exit. Scale 1 logged one 42-ms shader link.
No copy readback requests in selected intervals. Main sustained cost
is unlikely to be pixel fill alone. EFB readback reads full scaled
RGBA and float depth buffers before decimating to native size.

UC_GX_FASTPATH=ON uses a build-local copy of pinned gx.cpp:
- Avoid locked exchange on every inactive trace check; still atomically
  claim real requests.
- Cache texture usage mask, invalidated on actual masked changes to
  GEN_MODE, indirect reference and TEV reference registers.
- Skip sync_textures when no dirty map.
- UC_GX_HASH_PROFILE=1 reports cumulative hash time, bytes and calls by
  category at existing gx_report() calls. No algorithm change.

Verification: actual generated gx.cpp compiled with Clang 17 C++20 Release
against pinned headers; one million randomized masked BP writes, using
extracted original and generated functions, matched usage masks at every
write and repeated lookup. No Windows native link or FPS measurement yet.
Use UC_RENDERER_PERF=ON and UC_GX_FASTPATH=ON together; WIIKIT_PERF=1 and
UC_GX_HASH_PROFILE=1 for profiling, exit normally for cumulative counters.
Keep the original settings and resolution for A/B tests. Profiling adds
overhead, so compare normal performance with both profilers unset.
