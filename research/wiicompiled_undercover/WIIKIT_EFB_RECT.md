# Packed two-dimensional EFB transfer pilot

Owner phase-2 write-watch run confirms frequent 8x8 depth-peek
patterns, with the old compact path transferring 76800 bytes per
interior capture. No assumption that the first peek is a fixed corner.
New opt-in UC_EFB_RECT=1 additionally requires UC_EFB_COMPACT=1,
UC_EFB_GATHER=1, GX fastpath, renderer perf and internal scale >1.
No new build option. Default remains existing row-strip transfer.

Keep the exact full native color/depth GPU snapshot (2703360 bytes).
The existing compute shader also writes a packed, clipped rectangle
of radius 7 around the first valid depth peek to a nonoverlapping
1800-byte tail of the same SSBO. A single GetNamedBufferSubData reads
the tail instead of the row strip. Both X and Y are checked on each
subsequent peek. A miss expands the original retained full GPU
snapshot, not the current EFB. Color and depth are both preserved.
UC_EFB_COMPACT_VERIFY=1 compares compact data to the existing
independent scaled readback reference, and also checks expansion.
The full gather path resets packed extent to zero. Buffer capacity
increases by 1800 bytes. The shader gains a uniform branch even in
row mode; GPU equivalence and driver performance require Windows
validation. No GPU dispatch or synchronization is eliminated.

Interior transfer: 76800 -> 1800 bytes (97.65625% smaller, 42.67x).
At edges the rectangle may be smaller. This is a byte-count reduction,
not a predicted FPS gain. The GPU still samples the full EFB, and
the blocking read may be dominated by completion of previous draws.
A rectangle miss adds a full snapshot transfer; measure expansions.

Existing UC_EFB_COMPACT log records captures, expansions and actual
cumulative bytes; UC_EFB_RECT enabled line confirms the new path.
First validate with UC_EFB_COMPACT_VERIFY=1, UC_SYNC_PROFILE=1
and UC_EFB_VERIFY unset; use -PerformanceLog. For timing comparisons
unset verification, write-watch, hash profile and trace flags; compare
same route/settings with UC_EFB_RECT=0 vs 1 on this same binary.
No changes to simulation, quality settings or texture validation.

Validation actually executed locally: portable rectangle geometry
and reference comparison test at all 337920 native coordinates
with Clang C++17 -Wall -Wextra -Werror -O2 and O1 ASan/UBSan,
both passed. Local tested header SHA256
eb2418988b6aaee161c8af06057e13ca29aa6d5891e01c0042aa61f8e836952b;
test SHA256 a39e912f685ea42c12cf6e9c60bd417902cdf2f259d8a8a3a54e042613cd0e02.
Updated existing mock queue fixture to exercise the packed tail,
horizontal miss, retained generation, corruption and fallback in
both modes. That updated fixture has not been run locally in this
pass. Actual shader compilation, complete Windows build and
performance unverified. No proprietary assets or translated game
code committed.
