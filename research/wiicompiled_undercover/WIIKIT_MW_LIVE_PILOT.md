# Experimental Most Wanted live preset (RX9E69)

Owner keyboard run of 9010e7d: 62 context changes, state 0 during
frontend, 1 during initialization, 3 during active simulation, 4
during pause. State 3 also occurred with a nonzero SDA flag and
loading/subtitles. No prompt lookup calls observed; post-race result
screen was not identified in this trace. The previous classification
is not sufficient to guarantee all game contexts.

Opt-in pilot: CMake UC_PC_MW_PRESET=ON (requires UC_PC_HOST=ON),
runtime UC_PC_MW_PRESET=1, explicit launcher xbox or ps4 profile.
Other profiles, default builds and runs without the environment flag
retain previous behavior. No launcher token migration.

At GameDevice::PollDevice entry (802CED6C) on the guest polling path,
classify state 3 + zero SDA flag + validated frontend control chain
with no active control owner as a driving candidate. Everything else
uses the previous menu mapping (including analog trigger shortcuts).
Unknown/malformed frontend data does not qualify as driving.
This is a candidate classifier, not proven action dispatch. No guest
memory is modified. Publish context via a shared atomic generation.
At video_classic read under the existing pad mutex, transform the
normalized PC input into the MW map, retaining stick state and
connection. Per-channel gates suppress context-dependent held buttons
and pedals until release after an observed transition. Disconnected
state resets that gate when observed. Original host rumble unchanged.
All SDL input is still collected through the existing bridge.

Driving: south handbrake, east nitrous, west Speedbreaker, RB camera,
RT/LT analog throttle/brake, up event, down pursuit, View reset,
Menu pause. Right stick remains free look. Y/LB discrete look back,
map/SMS and manual shifting are not implemented. Left/right d-pad
reserved in driving. In menus previous PC mapping is retained.
A/B do not emit Classic A/B during classified driving. Original Wii
Classic art remains; no brand-specific prompt integration yet.

Local synthetic test_pc_mw_live.cpp passed Clang C++17 -Wall -Wextra
-Werror ASan/UBSan, including all 65536 raw menu button masks and
context/held-button/invalid-pointer checks. This is not a full build:
CMake anchor and host source integration checked by inspection only;
Windows gamepad tests pending. The guest poll entry has not been
observed with this classifier in actual gameplay; transient contexts,
poll ordering, device reconnects between reads and frontend pointer
lifetime require validation. Initial release must not default-enable
the pilot until tested. No original executable or translated source
included.

Configure -DUC_PC_MW_PRESET=ON -DUC_PC_INPUT_TRACE_FUNCTIONS=.
Set UC_PC_MW_PRESET=1 and select Xbox or PS4 in launcher. Releasing
held buttons after entering a new context may be necessary by design.
Unset UC_PC_MW_PRESET to return to old mapping without rebuilding.
