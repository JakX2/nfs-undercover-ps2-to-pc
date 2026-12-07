# Scenery visibility trace, stage 1

Owner screenshots show nearby foreground unchanged while distant
buildings and trees appear/disappear together, even with original
scenery distance. Cause unverified. Original Wii visibility/streaming
and aspect-dependent culling are candidates; host GX regression
not excluded. Do not change visibility lists or streaming budgets yet.

Build UC_PC_VISIBILITY_TRACE=ON (requires UC_PC_HOST); runtime
UC_VISIBILITY_TRACE=1. Both default off. Adds RAII scope tracing
to the existing translated implementations of DetermineStreamingSections
803BDA7C, WhatSectionsShouldWeDraw 803C1BEC and CullView 803C1ED4.
Supports f_ and orig_ implementation names, scans active translated
owners after all previous patches; rejects missing/duplicate owners.
No guest memory dereferences, writes or changes to CPU register values.
Each normally completed call logs raw input r3-r6, entry LR,
exit r3, host elapsed microseconds, sequence and host-thread-local
parent sequence. Exit records are in completion order; parent refers
to entry sequence, not necessarily a guest thread identity when
host/guest scheduling interleaves. Nonlocal exits may omit records.
Exit r3 is not assumed to be a count or even a return value until
the private original function ABI is confirmed. No actual section
IDs or per-object rejection reasons are captured in this stage.
Max 30000 traced entries per process, one limit notice; output can
affect timing, so do not use this run as a performance benchmark.
Reproduce promptly after loading. No game code/assets committed.

Validation executed on Linux: Clang C++17 -Wall -Wextra -Werror
-O1 ASan/UBSan standalone test, runtime on and off, nested parent
and early return, cap and unchanged register assertions.
CMake synthetic fixture compiled with sanitizer flags, same
source owner for two functions, mixed orig_/f_ signatures;
runtime on/off and build off all passed. Tested git blob IDs:
header 7dacd50b70bc9eb3576840093e6d8d577570013f
hook cda828b4241d519bb1dafedc844a15e845f408cd
test 69d563745a54a32fc670504e8ccc5cd0a56dbd6b.
Real generated sources, Windows compilation and capture remain
unverified. If missing-function configure failure, stop and inspect
the actual generated source; do not relax the anchor blindly.

Next: capture short stationary camera reproductions at 16:9 and
4:3 (original scenery setting, same route, same GX profile).
Compare raw call/return patterns and verify function ABI using
owner-private generated bodies. Then add bounded output section
ID tracing only after the actual output pointer/count are verified.
Dolphin original Wii comparison remains essential to separate
original behavior from port-specific regression. No fix claimed.
