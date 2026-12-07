# Owner-local input context discovery

The Most Wanted action model is not yet wired to live gameplay. Its
menu/driving distinction is essential because the Classic A/B inputs
also act as pedals in the original game. Existing frontend package
traversal is useful for identifying individual UI screens but absence
of a package does not prove that the player is driving. Do not treat
it as a state machine.

This milestone introduces read-only observation of selected translated
function entries. No input bits, guest registers, guest memory or
controller prompt textures are modified. The candidate ranking is a
name heuristic, not a verified list of game flow functions. The actual
owner-private symbols.tsv and game binary were not available in the
local test environment. The owner retains all generated files privately.

In MSYS2 CLANG64, from research/wiicompiled_undercover:

    python pc_input_probe.py /c/UC-private/build-work/generated/symbols.tsv --limit 16
    targets=$(python pc_input_probe.py /c/UC-private/build-work/generated/symbols.tsv --limit 16 --addresses-only)
    cmake -S /c/UC-private/build-work/generated -B /c/UC-private/build-integrated "-DUC_PC_INPUT_TRACE_FUNCTIONS=$targets"
    cmake --build /c/UC-private/build-integrated --target wiiboot --parallel 6
    unset UC_GX_WRITE_WATCH UC_GX_HASH_PROFILE
    export UC_PC_INPUT_TRACE=1
    powershell.exe -ExecutionPolicy Bypass -File undercover_launcher.ps1 2>&1 | tee /c/UC-private/input-context.log

The first command lists address, heuristic score, and symbol. Save these
results locally for matching trace IDs. Review the list before building;
alternatively pass up to 32 explicit eight-digit hexadecimal addresses
separated by semicolons. Do not assume the auto-ranked candidates are
authoritative. The patch looks for exactly one active translated body
(f_ or orig_) per address, never the hook dispatcher. A hooked original
body may not execute if replaced by an HLE. Missing/duplicate bodies
fail configuration. No original file is modified.

In game, remain in the main menu for a few seconds, enter career/free
roam, drive for a few seconds, pause for a few seconds, resume, enter a
race, complete or leave it normally, and return to the menu. Exit
normally. Keyboard works for the trace, so physical gamepads are not
required. Each instrumented function prints at first call and at most
once per second while called (monotonic host milliseconds, guest
function address, LR, cumulative call count). This is sampled entry
telemetry: brief transitions within one second, return values, state
fields and calls suppressed by HLE are not guaranteed to be captured.
Use the named candidates and trace to choose specific action/state
handlers for narrower inspection. Never enable the MW map solely on
this evidence.

For normal play unset UC_PC_INPUT_TRACE. To remove the instrumented
entry calls entirely, configure with -DUC_PC_INPUT_TRACE_FUNCTIONS=
and rebuild. No performance conclusions should be drawn from this
diagnostic run.

Local validation: symbol inventory synthetic test; Clang C++17
ASan/UBSan counter tests (including 80000 concurrent calls); synthetic
CMake source replacement for direct and orig_ bodies alongside an
unmodified dispatcher, configure/build twice, runtime enabled and
disabled, and rejection of missing and duplicate addresses. These
passed. Private Windows translation/configuration, actual symbol
selection and runtime traces remain unverified. No original code or
assets were added to the repository.
