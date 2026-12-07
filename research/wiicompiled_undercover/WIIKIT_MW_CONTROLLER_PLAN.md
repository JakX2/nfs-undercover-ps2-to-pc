# Most Wanted-inspired PC controller implementation plan (RX9E69)

## Reference and scope

The owner supplied an Xbox 360 Most Wanted controls screen and a
Hungarian-language PS2-style controller diagram, along with Xbox and
DualShock 4 controller/glyph references. The Xbox image specifically
shows B nitrous, A handbrake, X Speedbreaker, Y and LB look back,
RB change camera, LT brake/reverse, RT accelerate and left stick steer.
Right stick up/down are shift actions in that reference. Its d-pad
labels are engage event/shop, world map, SMS and blacklist.
The separate PS2 diagram has a different scheme, including face-button
acceleration and R2 nitrous. The selected PC design instead uses the
Xbox layout on both modern pads, with equivalent physical PS4 positions.

Do not assume the reference game's functions exist in this Undercover
build. The actual Undercover Classic mappings established in
WIIKIT_PC_INPUT.md and undercover_pc_keys.txt are authoritative.

| Undercover action | Xbox | DualShock 4 | Known guest input |
|---|---|---|---|
| Accelerate | RT | R2 | Classic R |
| Brake/reverse | LT | L2 | Classic L |
| Steer | left stick X | left stick X | Classic left stick X |
| Handbrake | A | Cross | Classic Y |
| Nitrous | B | Circle | Classic X |
| Speedbreaker | X | Square | Classic ZR |
| Change view | RB | R1 | Classic d-pad left |
| Engage event | d-pad up | d-pad up | Classic d-pad up |
| Start pursuit | d-pad down | d-pad down | Classic d-pad down |
| Reset car | View | Share | Classic Minus |
| Pause | Menu | Options | Classic Plus |
| Menu accept | A | Cross | Classic A |
| Menu back | B | Circle | Classic B |
| Free look (UC-specific) | right stick | right stick | Classic right stick |
| Discrete look back | Y/LB | Triangle/L1 | unresolved |
| World map / SMS / manual shift | research | research | unresolved |

## Integration stages

1. Preserve existing INI tokens keyboard, wii_classic, xbox, ps4.
   No migration or additional launcher profile required. Keep original
   keyboard arrows/WASD and Wii Classic paths unchanged. GameCube PAD
   service and Wii Remote motion are separate tasks, not icon swaps.
2. Trace the original guest input/action dispatch and authoritative
   UI/driving state around startup, career, free roam, race, pause,
   event acceptance, loading, cutscenes and result screens. Prefer
   guest action-level routing over a renderer-side guess about the
   active screen. Never infer driving merely from absence of a menu
   or rely on host FPS. Publish state safely if crossing threads;
   keep original per-channel polling and disconnect behavior.
3. Connect the standalone model only once context is verified. Classic A
   and B double as acceleration and braking in driving, so do not OR
   menu and driving bits together. In menus preserve required navigation
   and accept/back; verify additional face/shoulder and trigger shortcuts.
   Suppress stale held context-dependent buttons across transitions until
   released; verify pause/unpause and hotplug. Unknown context in the
   prototype returns neutral, but is not a proposed unconditional live
   fallback; choose the live fallback from verified guest transitions.
   Preserve analog steering and free look. Existing analog trigger values
   and digital 0.15 threshold are not proof of proportional guest pedals.
4. Verify discrete look-back and any original map/SMS/gear functions in
   the private ELF or action tables before binding them. The prototype
   exposes a look-back request but does not emit a guessed guest button.
5. Art: independently draw Xbox and PS4 glyphs from the owner's references,
   preserving the original Undercover style, rather than importing a
   screenshot or an unrelated game asset. The existing texture override
   accepts a 256x256 diagram with complete RGBA8 mip chain (349524 bytes)
   and 32x32 glyphs with complete mip chains (5460 bytes each). Plan
   owner-local packs under controller_art/xbox and controller_art/ps4,
   with diagram.rgba and context-specific prompt atlases/manifests.
   A single legacy 9-slot pack (49140 bytes) is not sufficient for the
   new mapping: Classic X maps to Xbox B for nitrous, Classic Y maps to
   Xbox A for handbrake, and Classic A/B can refer to menu or pedals.
   Route prompts by verified FNG object/action context, not only texture
   fingerprints. Keep source art independently authored and game-derived
   captures private. Preserve original callout geometry only if labels
   and icon positions match; otherwise patch identified FNG objects.
   Do not enable a wrong global atlas merely because its byte size fits.
   Launcher clears old art paths when switching profiles; pass the selected
   validated diagram and context-specific prompt files once the renderer
   and frontend understand the new schema. Missing art must not break input.
6. Windows validation: physical Xbox and DS4 USB/Bluetooth as available;
   main menu, all directional navigation, race launch, pedals separately
   and simultaneously, steer, handbrake, nitrous, Speedbreaker, camera,
   event/pursuit, reset, pause/resume, held buttons across transitions,
   disconnect/reconnect, rumble, results and save/load. Confirm displayed
   glyphs match effective actions in each screen; regression-test keyboard
   and Wii Classic. Do not mark support complete before these checks.

## Implemented in this milestone

Standalone pc_mw_bindings.h action-map model and test_pc_mw_bindings.cpp.
The model is deliberately not included by pc_host.cmake or any live runtime
source. No controller behavior, art, launcher token or performance setting
changes in the actual game yet. Its Classic bit constants match pinned
WiiKit video.cpp at a60fb598e1e1482be8e674187b088bc5a81cd4f4. The action
mapping follows the verified existing keyboard-to-Classic table. Menu
extra face/shoulder mapping follows the old PC profile, with pedals
suppressed in the model; actual guest menu shortcuts remain unverified.

Local Clang C++17 -O2 and ASan/UBSan -O1 with -Wall -Wextra -Werror
passed 65536 combinations (4096 button masks x 16 pedal combinations)
in all three modeled contexts, plus out-of-range and nonfinite pedal
inputs. This tests mapping logic, not guest state discovery or hardware.
No private executable, translated code or reference images committed.

Build and run standalone: clang++ -std=c++17 -O2 -Wall -Wextra -Werror
test_pc_mw_bindings.cpp -o test_pc_mw_bindings && ./test_pc_mw_bindings

Blocker for live integration: authoritative menu/driving action context
and unverified guest action handlers. Do not replace the currently
working bridge with the prototype before resolving these.
