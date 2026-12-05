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

## F1 debug car customization gate (2026-12-05)

Source lead: The Cutting Room Floor, Need for Speed: Undercover
(PlayStation 2, Wii), Debug car customize section, owner-supplied
offline page revision 2001126:
https://tcrf.net/index.php?title=Need_for_Speed:_Undercover_(PlayStation_2,_Wii)&oldid=2001126
The reported RX9E69 flag is 0x8070C0B4. Independently checked
against the pinned original DOL SHA256
16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4.
Startup establishes r13=0x8070E8E0; the frontend constructor
at 0x80433DEC reads byte r13-0x282C at 0x80433EE0, compares
it to zero and skips an additional menu entry when zero.
The target byte is in the original BSS region. Do not write a
32-bit value based on the external patch notation.

The 110-instruction constructor was privately regenerated using
the pinned WiiKit emitter; normalized no-comments function SHA256
91102ecc36acd74cdb5c0930410dc622a75c3ce8460479fa1918528140d283a8.
The new CMake hook requires exactly one matching generated
constructor and this digest. A changed function fails configuration.
It changes only the original flag read in the verified branch.
The F1 graphics dialog exposes Enable/Disable debug customization.
An atomic host request defaults false; the guest read returns the
original byte unless requested and the expected SDA base matches.
No direct guest RAM write, guest call injection, config persistence,
or change to other menu entries. Turning the override off restores
the original read; it does not forcibly close an existing menu.
The menu must be reconstructed for a visible effect. The exact
visible menu label, activation path, and save/customization effects
are not yet Windows-verified. Use a disposable save for testing.

Actual checks: separate-TU test, Clang C++17 with ASan/UBSan,
3840 cases (all byte values, five SDA bases, off/on/off).
The CMake hook configured and compiled the privately reconstructed
original function against pinned WiiKit ppc.h; changing the read
offset caused the expected fingerprint rejection. F1 header
reconstructed byte-identically from repo (original blob
7300498ed020f803b87e47d255a0de52c15bdbb7), patched and tested
with mock SDL dialog functions under ASan/UBSan (toggle on/off,
resume, cancel/error, invalid choice, existing tint and exit).
Mock UI is not a real SDL/Windows test. Full integrated Windows
build and actual frontend behavior still pending. No proprietary
generated source committed. Existing preset and vehicle modes unchanged.

Owner validation: rebuild the existing integrated build with
UC_PC_HOST=ON. Open F1, enable debug customization, resume,
return/re-enter the relevant frontend menu. Look for
UC_PC_DEBUG_CUSTOMIZE requested=1 applies_on=frontend_rebuild
and UC_PC_DEBUG_CUSTOMIZE gate original=0 selected=1 (the original
byte may differ). The latter is printed once per process on the
verified enabled read. Observe whether a debug customization
entry actually appears and whether it opens. Disable the request
and reconstruct the frontend again. Do not assume the toggle
immediately opens/closes a guest menu or proves asset compatibility.

### Windows frontend confirmation (2026-12-05)

Owner reported the F1 request marker and supplied a screenshot of
the native main menu with the original selectable Car(debug) entry
highlighted. This verifies visible menu-entry restoration after
frontend reconstruction. Opening the entry, customization behavior,
save effects and disabling/reconstructing the menu remain unverified.
No runtime changes in this documentation update.

### Windows debug customization screen confirmation (2026-12-05)

Owner entered Car(debug) and supplied a screenshot of the original
vehicle part inspection screen rendering on the native Windows build.
Visible fields: CarName eclipsegt, LookupSlotID BASE, PartInfo (1/1),
Name BASE KIT00, PartID BASE, Car ECLIPSEGT, Model 0x842ff4b9.
The screen shows MISSING STRING and an L2 Help prompt. This confirms
entry and rendering, not yet part editing, preset selection, save
behavior or the off/reconstruction test. Model identifier semantics
remain to be checked. No runtime changes in this documentation update.

### Owner F1 toggle confirmation (2026-12-05)

Owner reports that the F1 debug car customization toggle works on
Windows. Together with the earlier menu-entry and part-inspection
screenshots, this closes the initial implementation milestone.
Part-editing, save effects, full asset compatibility and explicit
on/off reconstruction regression evidence remain outstanding.
No runtime code changes in this documentation update.
