# PC keyboard profile (Most Wanted 2005-inspired)

WiiKit's pinned runtime supports the Classic Controller extension and
external key configuration files. Undercover's default game layer used
a Wii Remote only. This opt-in selects Classic while preserving the
original default behavior and the title's 176-byte KPADStatus stride.
Upstream Classic KPAD extension fields end at 0x84, within that stride.

Set UC_CLASSIC_CONTROLLER=1 and launch with --keys pointing at
undercover_pc_keys.txt. The owner supplied the original Most Wanted PC
readme controls as the target and reported the HOME and early warning
fixes working on Windows on December 4, 2026.

| Undercover action | Keyboard | Classic input |
|---|---|---|
| Accelerate / brake | Up / Down | R / L |
| Steer | Left / Right | Left stick X |
| Handbrake | Space | Y |
| Speedbreaker | Right Ctrl or G | ZR |
| Nitrous | Left Alt, Right Alt or X | X |
| Reset car | R | Minus |
| Engage event | W | D-pad Up |
| Change view | C or A | D-pad Left |
| Start pursuit | S | D-pad Down |
| Alternate Speedbreaker / navigation | D | D-pad Right |
| Pause | Escape or Tab | Plus |
| Menu accept | Enter or Keypad Enter | A |
| Menu back | Backspace | B |
| Freelook | IJKL | Right stick |

Main Enter retains the previous menu-confirmation binding (Classic A,
which also accelerates in the game). W engages events via D-pad Up.
A game-context-dependent Enter accept/engage mapping remains future work. WASD still provides D-pad navigation. Manual gear shifting,
blacklist, world map, SMS, next song, discrete look-behind and camera
pull-back are not verified equivalents in this Classic layout; do not
map them to unrelated actions. In particular L is freelook right,
not a verified look-behind action.

The keyboard profile does not require rebuilding except for the new
Escape handling. With the updated UC_PC_HOST=ON build, when keyboard
input is enabled and Escape is assigned to Classic Plus, it is no longer
intercepted by the blocking host pause dialog. F10 opens that dialog;
F11 and Alt+Enter still toggle fullscreen. Tab remains a guest-pause
fallback on older binaries. The host dialog is distinct from game pause.
Escape remains the original host shortcut when no such binding exists.
F10 should be kept unbound in custom profiles.

The new profile was checked for duplicate keys within the Classic
section, and the host patch anchor was checked against pinned video.cpp.
The new layout and changed host shortcut require Windows testing.
No gameplay or full Windows build of these changes has been verified.
The original Wii Remote bindings and controller artwork remain unchanged.
Users may edit the external profile without recompiling. To revert,
unset UC_CLASSIC_CONTROLLER and omit --keys.

References:
- Owner-supplied Most Wanted (2005) PC readme keyboard table.
- Original Undercover Wii Classic Controller controls screen.
- WiiKit runtime/video.cpp, runtime/wpad.cpp, runtime/wiiboot.cpp at
  a60fb598e1e1482be8e674187b088bc5a81cd4f4.
