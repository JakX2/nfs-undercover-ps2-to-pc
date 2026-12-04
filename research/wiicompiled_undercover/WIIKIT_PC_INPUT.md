# Experimental PC keyboard profile

WiiKit's pinned runtime supports the Classic Controller extension and
external key configuration files. Undercover's default game layer used
a Wii Remote only. This opt-in selects Classic while preserving the
original default behavior and the title's 176-byte KPADStatus stride.
Upstream Classic KPAD extension fields end at 0x84, within that stride.

Set UC_CLASSIC_CONTROLLER=1 and launch with --keys pointing at
undercover_pc_keys.txt. The default profile uses Up/Down for R/L
(accelerate/brake), Left/Right for the horizontal left stick (steering),
left Shift for X, Space for Y, Q for ZR, R for Minus, Tab for Plus,
Return/Backspace for A/B, WASD for the D-pad and IJKL for camera stick.
Within the Classic Controller section the arrow keys are exclusive to
driving. The Wii Remote section retains its previous bindings. The
arrow-key profile is source-checked, not yet Windows gameplay-tested.
Users can edit the external file without recompiling. For a custom
layout, avoid binding driving and unrelated D-pad actions to the same
physical key. The original controller artwork remains unchanged.
These are intended mappings based on the original Classic controller
layout; the game's extension detection, menu prompts, pedal behavior,
and other actions need a Windows gameplay retest. Do not treat the
profile as verified until then. F11/fullscreen and Esc/host pause remain
upstream fixed shortcuts. To revert, unset UC_CLASSIC_CONTROLLER and
omit --keys. No change to the original executable or handling code.

References:
- WiiKit runtime/video.cpp, runtime/wpad.cpp, runtime/wiiboot.cpp at
  a60fb598e1e1482be8e674187b088bc5a81cd4f4.
- https://strategywiki.org/wiki/Need_for_Speed:_Undercover/Controls
