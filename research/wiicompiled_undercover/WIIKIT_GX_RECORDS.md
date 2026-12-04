# Resolved sampling profiles and GX record/FIFO experiment

Owner resolved samples at 1fa261e, 12 guest and 11 renderer central
post-gather intervals; 64161 / 58919 total samples. These are wall-clock
samples of separately run threads, not CPU utilization or synchronized
workloads. Only top 80 executable bins and top 40 DLL caller bins are
reported each interval; diffuse game-code samples are underrepresented.
Named guest shares: snapshot compare via ucrtbase 13.60%, save 1.24%;
vertex decode 5.69%; MMIO write 4.88% direct + 3.59% ntdll +
0.20% libc++ + 0.06% ucrt; GX burst 3.70% direct + 0.55% ucrt;
parse 1.97% direct + 0.32% ucrt; idle 4.17%; EFB wait 2.62% ntdll.
Renderer video_run via ntdll 62.65%, draw via ntdll 24.59%,
draw via ucrt 4.43%, draw via NVIDIA GL 2.40%. Exact wait reasons
require a scheduling/driver trace. Not a complete CPU profile.
No proprietary executable or raw game-derived data included.

Astra's independent review correctly noted that the FPS counter is
XFB-copy events, not verified unique displayed frames; performance
scopes overlap. The largest named hotspot is exact texture validation.
Do not skip comparisons using guessed resource lifetimes. Next measure
write generations including DMA/native writes before attempting that.

New optional UC_GX_RECORDS=ON build setting requires GX_FASTPATH.
Runtime UC_GX_RECORDS=1 suppresses repeated identical pure BP records
from an explicit allowlist and unchanged entire XF ranges after first
emission. Guest writes, BP mask consumption, trace, texture dirtiness,
side-effect commands, TEV colour bank writes and copy triggers remain
unchanged. This may allow larger existing draw batches and fewer
conservative EFB readback invalidations. State shadow follows emitted
records, not assumed initial renderer state. No new texture caching.
UC_GX_FIFO_BULK=1 independently replaces byte-wise FIFO RAM stores
with a 32-byte copy only for aligned contiguous MEM1/MEM2 bursts,
preserving the pointer and end wrap exactly. Unusual pointer
configurations retain scalar loop. No lock or interrupt change.

Clang 17 Release generated GX object compiled with snapshots, parser
and records enabled. Standalone model test 200000 randomized iterations
(60146 BP skips, 99198 XF skips), 1000000 randomized FIFO candidates
(700186 eligible comparisons), boundary and side-effect exclusions.
O2 and O1 ASan+UBSan passed. This is not an end-to-end rendering or
hardware test. Actual Windows performance and visual correctness
unverified. Test each switch independently, then together. Use
UC_GX_RECORD_PROFILE=1 to collect counters in diagnostic runs; unset
all profilers for timing comparisons. Preserve reference executable
and save directory. No speedup prediction.
