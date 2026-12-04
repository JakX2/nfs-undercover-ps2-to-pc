# PC startup settings and experimental racing gamepad

Opt-in build option UC_PC_HOST=ON requires UC_RENDERER_PERF=ON.
The existing pinned renderer pipeline additionally checks wiiboot.cpp
identity and generates both changed source files in the private build
directory. No changes to game code or assets. Settings are read before
guest initialization. Without --config, original defaults remain.

Copy undercover_pc.ini to a writable private location and use
wiiboot EXTRACT_DIR --config FILE [ordinary options].
--config must immediately follow the disc path. Later ordinary command
line arguments override corresponding video options from the file,
including --windowed to override fullscreen. Explicit missing, invalid,
unknown or duplicate settings fail before boot. Plain key=value format,
case-sensitive, whole-line # or ; comments, no inline comments.
No automatic saving of F11 changes or in-game menu settings. The aspect
option uses existing SYSCONF behavior: explicit 4:3 or 16:9 changes the
console setting on disk. console leaves it unchanged. It does not patch
the game's projection or remove letterboxing. Internal scale and host
window size are separate. VSync off preserves existing VI pacing;
on/adaptive request SDL swap intervals, with fallback to off if
unsupported. Host driver behavior and frame pacing are unverified.

gamepad=classic retains existing SDL mapping. gamepad=pc selects a
physical-position layout for all connected Classic Controller pads:
Xbox south A / Cross = accept (Classic A), east B / Circle = back
(Classic B), west X / Square = handbrake, north Y / Triangle = nitrous,
RT = accelerate (Classic R), LT = brake/reverse (Classic L),
RB = Speedbreaker (ZR), LB = ZL (unused in the observed controls screen).
Sticks, D-pad, Start, Back, Home and channel assignment retain upstream
behavior. Triggers preserve normalized analog values and assert digital
pedal bits above 0.15; game-side analog response is not yet demonstrated.
A/B retain their original racing actions as well as menu actions. This
mode requires the existing UC_CLASSIC_CONTROLLER=1 setting. Keyboard
bindings are unchanged; IJKL right stick is already implemented in the
pinned upstream video.cpp and did not need a patch. Original Wii button
artwork is unchanged. No claim of split-screen validation.

Validation: Clang 17 Release generated video and wiiboot translation
units compiled with existing renderer, GL state cache and EFB gather
enabled, using local pinned source and SDL headers. Standalone test
passed with -Wall -Wextra -Werror -O2 and ASan+UBSan at -O1:
16 malformed configs rejected, defaults and valid CRLF input checked,
2304 controller combinations. Not a complete linked Windows build or
gameplay test. No performance claim. Preserve current baseline and use
the same NAND directory only if desired; explicit aspect changes persist.
The initial sample deliberately uses the known scale 2, VSync off,
classic controller layout and existing console aspect.

Next: validate startup settings on Windows, assess native projection and
frontend assets against the original executable/resources, replace
actual button artwork and localized Wii-specific text, and provide a
real PC controls/settings screen rather than treating this INI as final UI.

## Disable the Wii HOME Menu

The supplied keyboard profile leaves HOME unbound. With UC_PC_HOST=ON,
HOME input is additionally filtered by default (including without a config
file). The filter runs after keyboard, scripted and SDL gamepad merging,
for the Remote and all four Classic Controller channels, before the state
is published. No other buttons, sticks, connection state or trigger values
are altered. Set wii_home_menu=on in the INI to restore HOME input for
debugging; add Home = H to a private key profile if keyboard access is needed.
This only blocks entry through published host input; it does not remove
or rewrite the original guest HOME Menu or dismiss an already open menu.
Owner testing on December 4 reported the HOME and early strap-screen
fixes working. In the newer Most Wanted-style profile, Escape is guest
pause when Classic keyboard mode is enabled and Escape is bound to Plus;
F10 opens the host pause dialog. Tab remains a guest-pause fallback.
The changed Escape routing is source-checked, not Windows-tested.
