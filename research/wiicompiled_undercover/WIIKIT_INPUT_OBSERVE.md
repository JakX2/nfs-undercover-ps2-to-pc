# Input context and action prompt observation

The owner DOL extraction succeeded: 117 physical input descriptors
and seven driving categories. The RX9E69 Classic names use NGC_,
whereas the separate device 0x100 (GameCube) uses WNGC_. Device 0x101
has wheel-related names. Classic has distinct analog pedal inputs.
These descriptors are not action bindings. Do not patch their global
table to change menu and driving behavior simultaneously.

Next diagnostic extends existing entry trace for FetchWiiValues and
the two named prompt lookup functions. It reports changes in the
simulation state, SDA inhibit word (semantic name still provisional),
KPAD device and current frontend package, plus distinct prompt
category/action/port/result tuples. It uses the original getter's
SDA and object offsets and existing bounded package reader; invalid
addresses yield unknown values, not an inferred driving mode.
The prompt scope observes the return register without modifying it.
Deduplication is bounded per native thread (256 context changes,
512 prompt tuples). Context may alternate across devices; package
absence and sim=3 alone are not proof that driving is active.
No live profile or art changes. No game-derived dumps committed.

Configure UC_PC_INPUT_TRACE_FUNCTIONS to
802CD790;801BA954;801BAA2C;801AC79C;801ACCB4;801D05D0;802D7010
and rebuild wiiboot. Run with UC_PC_INPUT_TRACE=1, use keyboard,
visit controls screen, drive, pause, resume, finish a race,
return to menu and exit. Capture stderr/stdout. Disable the trace
for normal use. Full native Windows integration remains untested.

Validation: standalone test_pc_input_observe.cpp passed Clang C++17
-Wall -Wextra -Werror with AddressSanitizer and UndefinedBehaviorSanitizer
in the local Linux container. This covers bounded reads, absent and
invalid state, deduplication, capacity limits and observing a result
at scope exit. CMake changes inspected against the current trace
anchors; no full CMake or owner build tested in this milestone.
