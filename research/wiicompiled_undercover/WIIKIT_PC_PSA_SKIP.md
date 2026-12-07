# PC controller introduction dismissal

Owner-provided RX9E69 boot-flow dump confirms HandleButtonPressed
(801CCDBC) checks state 15 and invokes the original virtual transition.
HandleScreenTick (801CC7B8) normally does no work in state 15.
Prior Windows trace identifies FePSAScreen.fng as an active startup
package. The patch requires both observations at runtime; it does not
assume the numeric state alone identifies the package.

Optional build UC_PC_SKIP_PSA=ON. Explicit keyboard, xbox, ps4
profiles enable the one-shot dismissal by default, with
UC_PC_SKIP_PSA=0 disabling it at runtime. Other profiles and
unspecified device retain original behavior. Exact SHA256 identities
of both owner-local functions are required. No translated code
committed. The original handler is invoked from the tick entry with
the same guest context, then the tick returns. No synthetic physical
button, direct boot-state assignment, allocation bypass, or texture
hiding. Log identifies an attempted original completion, not proof
of successful advancement.

Standalone profile/one-shot tests actually passed Clang C++17
-Wall -Wextra -Werror ASan/UBSan on Linux. CMake/source integration
and Windows startup are not yet tested. State/package coincidence
and the safety of invoking completion at the tick entry require
owner verification. If the screen remains or startup stalls, set
UC_PC_SKIP_PSA=0 and restart. Original warning option and other
startup screens are unchanged. PS4 title and autosave presentation
fixes from ecd19b5 remain included.
