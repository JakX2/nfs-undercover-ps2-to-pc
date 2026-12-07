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

## 2026-12-06: launcher custom keyboard bindings and controller profile selector

The original action-to-Classic-controller mapping is guest-side; WiiKit's `--keys` parser already supports external keyboard/mouse aliases. The launcher now offers arrows, wasd and custom. The new Edit custom keyboard bindings dialog shows all 23 Classic virtual controls, using the verified action names above and explicitly marking unverified ZL and normally disabled Home. Type supported SDL names exactly, comma-separated for aliases; blank optional fields are unbound. F-keys are excluded to avoid host/debug shortcuts; Escape may only map to Plus. Conflicting physical key names within the Classic section and empty accept/back/throttle/brake/pause/steering mappings are rejected. Alt+Enter remains a host fullscreen shortcut. Reset arrows/WASD seeds the editor without modifying either shipped profile. Save custom writes a UTF-8 no-BOM profile atomically with backup to Root/undercover_pc_keys_custom.txt, preserving the original Wii Remote section and fixed Classic Input/Face Buttons/Dead Zone settings. Save settings or Play persists the selected custom profile in undercover_pc.ini. On Play, the launcher validates and canonicalizes the custom file through the shipped arrow template before passing --keys; no missing-file silent default. It sets UC_PC_CUSTOM_KEYS=1, clears fixed keyboard/control/prompt artwork overrides, and disables the exact "Press Enter to Continue" replacement so custom controls do not display a known false key prompt. Original Classic button labels remain, not dynamically generated key glyphs. No change to guest action semantics, physics or input polling. No full arbitrary-key capture or per-context remap yet.

The launcher also exposes the existing gamepad=classic|pc host profile (default classic). PC uses existing positional face/shoulder mapping and analog triggers with a 0.15 digital pedal threshold; no new gamepad translation was implemented in this round. Controller-specific remapping, axis inversion, dead-zone UI, live input capture, actual proportional trigger response and dynamic pad prompts remain to be tested/developed. SDL gamepad enumeration and hot-plug behavior unchanged. The settings parser and synthetic C++ regression pass; test_pc_custom_bindings.ps1 and extended test_launcher_settings.ps1 are available but not executed locally because Windows PowerShell/WinForms is unavailable. Actual Windows editor, binding round-trip, startup prompts and controller gameplay pending. Use a disposable profile for the first test; existing default profiles untouched.

## 2026-12-06: explicit original controller schemes, custom binding UI deferred

Owner requested the original Wii Remote, GameCube and Wii Classic diagrams plus the established PC keyboard layouts, deferring arbitrary custom bindings until prompt generation is ready. Xbox/PlayStation-specific prompts are deferred per the latest scope. Launcher now exposes Control scheme = Keyboard or Wii Classic Controller, retaining Arrows/WASD under Keyboard controls. The keyboard selector is disabled for Wii Classic; both options require restart. The previous custom editor and its tests remain in the repository for future work, but are no longer loaded by the launcher. An old keyboard_preset=custom selection migrates to arrows on the next save; existing custom file is not deleted or overwritten. The previous gamepad and input INI keys are retained for legacy direct launches; explicit control_device overrides them after parsing, independent of order. Keyboard uses input=2 (keyboard), Wii Classic uses input=1 (SDL gamepad) and original positional Classic mapping, not the experimental racing-pad mapping. This is a startup choice, not last-input switching. A real Classic Controller requires an adapter/driver exposing the appropriate SDL gamepad controls; actual hardware gameplay is unverified. Wii Classic mode removes inherited keyboard diagram, prompt and Backspace artwork paths, disables the keyboard-only label and autosave artwork cleanup flags, and keeps the original title button text via UC_PC_CONTROL_DEVICE. General PC frontend cleanup remains active. Direct launches need the corresponding environment and artwork choices; no universal device-aware frontend yet.

Original GameCube support is present in the private RX9E69 ELF (SHA256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0): ActualReadJoystickData at 8034cd24 calls PADRead (8052e98c) then PADClamp (8052dcd0); PlatformInitJoystick (8034d080) also calls PADRead. The status array at 806569b0 has four 12-byte entries, button halfword at +0, stick bytes +2..5, trigger/analog bytes +6..9 and signed error byte +10. Original polling uses PADReset (8052e61c). The pinned WiiKit runtime has Classic and core Remote WPAD paths, but no PADRead host service in runtime/hooks.txt, hw.cpp, wpad.cpp or services_stub.cpp. A genuine GameCube mode needs an SDL-to-PADStatus bridge, correct detection/reset and controller-selection behavior, preserving original PADClamp. Do not claim a Classic-to-GameCube icon substitution provides GameCube input. Existing Wii Remote PadState has keyboard/mouse buttons, pointer, shake and limited synthetic tilt; it does not implement genuine horizontal motion steering or physical Wiimote sensor integration. Neither Wii Remote nor GameCube is exposed as a supported selectable mode yet. Next priority is GameCube PAD service and guest controller detection, then Wii motion path; retain original in-game artwork for each.

Validation: exact pc_settings.h blob 33e738eb25a33705a7c1d08b73935cca47d318f7, pc_input_device.h 1e5489ea47fcadbcef8c6393d82245a1f454ca36 and test_pc_input_device.cpp b3ef03aabc8191925c8670b50b6c36ce14bc58c2 passed Clang C++17 -Wall -Wextra -Werror ASan/UBSan, along with existing brightness/config test. Tested explicit scheme precedence over old input/gamepad in both orders, legacy compatibility, unsupported and duplicate selections rejected, keyboard title gate and preset migration behavior at parser level. Launcher source and final environment handoff read back; updated test_launcher_settings.ps1 covers persistence. Windows PowerShell, WinForms, real Wii Classic controller gameplay and actual guest prompt behavior remain unverified. No original binaries, artwork or translated shards committed. Graphics settings and public Alpha unchanged.

## 2026-12-07: explicit PC gamepad profiles and resolution labels

The owner requested Xbox, PS4, original Wii options and keyboard. Launcher
now exposes Xbox and PS4 profiles in addition to Keyboard (arrows/WASD)
and Wii Classic Controller. Xbox/PS4 use the existing SDL normalized
positional PC racing mapping through the verified Classic ABI path:
south/east accept/back, west handbrake, north nitrous, shoulders ZL/ZR,
left/right triggers brake/throttle (analog values plus digital threshold).
Both profiles use the first SDL gamepad on channel 1, not a hardware-brand
filter; the names describe the intended layout. Start/Back, d-pad, sticks,
hotplug and rumble retain upstream implementation. Original Classic
artwork/prompts are kept for all gamepads; brand-specific glyphs, actual
proportional guest trigger response, and physical pad tests remain open.
The original Wii Remote and GameCube PAD modes are not exposed as working
options: actual WPAD motion and PAD service work is still required.

Explicit xbox/ps4 settings select input=pad and racing_pad=true regardless
of old input/gamepad keys. Existing keyboard and Classic INI values are
unchanged. Internal scale dropdown uses visible labels 480p/960p/1440p/
1920p at 1x/2x/3x/4x, alongside exact EFB sizes 640x528, 1280x1056,
1920x1584, 2560x2112. The p labels describe the typical 480-line image
scaled by the multiplier, not the output resolution or the full EFB.
Auto and original numeric INI tokens remain unchanged; presets use the
same mapping. Output size remains separate. No shader, game logic or
performance-default changes.

Validation: standalone profile parser/label/gate test passed Clang C++17
with -Wall -Wextra -Werror ASan/UBSan locally. Extended settings-parser
and PowerShell persistence fixtures included; the full Windows launcher,
native game integration and actual gamepad behavior are not tested here.
