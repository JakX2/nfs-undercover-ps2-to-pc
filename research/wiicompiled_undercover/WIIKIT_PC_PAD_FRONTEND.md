# PC pad frontend polish, 2026-12-07

Owner reports PS4 bindings generally working with the 9b3ca38 pilot.
This is physical controller smoke-test evidence, not exhaustive
validation of every action, trigger range or transition. Screenshots
show original Wii Remote instruction screen and original A title prompt.

Use the existing exact localization hash and complete English string
guard for the PS4 Cross title prompt. Xbox keeps the original A text;
keyboard and legacy behavior preserved. Launcher now retains the
existing autosave presentation cleanup for Xbox and PS4 as well as
keyboard; Wii Classic retains original notice. No actual autosave,
loading, warning completion, button mapping or artwork pack changes.

The Wii Remote instruction screen is not the early strap warning
handled by pc_startup.cmake, nor the Loading.fng autosave reminder.
Earlier trace shows FePSAScreen.fng during startup; likely owner of
the instruction screen, but its original completion handler still
needs inspection before bypass. Do not hide a blocking package with
no verified completion transition. Need owner-local symbol inventory
of PSA screen names and their method bodies. Brand-specific diagrams
and gameplay glyphs remain pending.

Standalone test_pc_profile_frontend.cpp actually compiled and passed
Clang C++17 -Wall -Wextra -Werror with ASan/UBSan on Linux. Exact tested
header SHA256 b1b509ee14127b84f11095b1a68ecddaec5e5d0ecd9ed7ad59ab3e4b1d6c5c5d;
test SHA256 59acb66edbbda4edb6b31395270e0bd1c8c7482e94ef078461a967cafbdc4c38.
Full Windows build, text render and launcher changes not tested here.
Pilot remains opt-in. No original data or translated sources committed.
