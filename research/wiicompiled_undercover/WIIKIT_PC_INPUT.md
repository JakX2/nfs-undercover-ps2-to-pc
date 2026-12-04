# Experimental PC keyboard profile

WiiKit's pinned runtime supports the Classic Controller extension and
external key configuration files. Undercover's default game layer used
a Wii Remote only. This opt-in selects Classic while preserving the
original default behavior and the title's 176-byte KPADStatus stride.
Upstream Classic KPAD extension fields end at 0x84, within that stride.

Set UC_CLASSIC_CONTROLLER=1 and launch with --keys pointing at
undercover_pc_keys.txt. The profile uses W/S for R/L, A/D for the left
stick, left Shift for X, Space for Y, Q for ZR, R for Minus, Tab for Plus,
Return/Backspace for A/B, arrows for the D-pad and IJKL for camera stick.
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
