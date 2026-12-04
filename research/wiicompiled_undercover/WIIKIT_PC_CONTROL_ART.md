# PC controls artwork investigation (RX9E69)

The default external Classic Controller keyboard profile now drives with
arrow keys. WASD is reserved for the D-pad, and other bindings are
unchanged. No rebuild should be required for the profile itself.

Private owner archive inspection on December 4, 2026:
- NFS/FRONTEND/FRONTB1.BUN contains a FRONTENDTEXTURES pack and a
  KEYBOARD_BUTTON entry.
- NFS/GLOBAL/FE_OPTIONS.BUN contains a JDLZ-compressed
  FeControllerConfig_Rev.fng at file offset 0xdeec (222732 bytes decoded).
  Its resource references include loading_controller_rev_c6.tga,
  loading_controller_rev_c1.tga, loading_controller_rev_c5.tga,
  loading_controller_gc_c1.tga, D-pad textures, and FONT_NFS_BODY.ffn.
- GLOBAL/GLOBALB.BUN contains GLOBALTEXTURESREVOLUTION, with individual
  Classic Controller button textures and LOADING_CONTROLLER_REV_C6.
  The latter was visually decoded as a diagonal white Classic Controller
  on a transparent background. Its 256x256 base image decodes as tiled
  big-endian RGB5A3, with 4x4 blocks, at 0x1d2280 + 0x182c80.
  The texture record reports 0x2aa80 bytes including other levels.
  The full mip chain layout has not yet been verified.
- JDLZ decompression of both FRONTB1.LZC and GLOBALB.LZC exactly matched
  the corresponding uncompressed BUN files in the private owner data.
  GLOBALMEMORYFILE.BIN also contains a compressed copy of GLOBALB.BUN.
  Changing only a loose BUN is therefore not guaranteed to change
  the loaded data.

The controller screen is not established to be a single baked screenshot.
The FNG screen references the controller image, separate fonts and other
resources. The C6 asset is a plausible contributor but the active object
and transforms must be traced in the real menu. Replacing it globally
could also alter controller registration and loading screens.

Next implementation: identify the active FNG objects and text labels,
select a keyboard-only layout for PC keyboard use while retaining
controller artwork for gamepads, and use an owner-local resource override
or validated repack of the actual runtime input. A fixed graphic should
describe the shipped preset, not promise to track custom bindings.
Compare normal boot, controls screen, pause menu, keyboard and gamepad
behavior before calling the visual replacement complete.

Validation: original files extracted and inspected privately; two JDLZ
roundtrip comparisons against uncompressed originals, visually checked
RGB5A3 base-level extraction. No original files changed, no game images
or translated code committed. No in-game artwork replacement verified.

## Owner validation and second artwork test

Owner capture 7 from the actual in-game Classic controls screen contained
the 256x256 controller diagram and 32x32 Classic B icon. The first
content-matched keyboard texture override was confirmed visible on
Windows on December 4, 2026 after the local RGBA file was installed.
An earlier unchanged screen was caused by the replacement file being
absent, not a confirmed fingerprint mismatch. Owner screenshot showed
60.0 FPS at the controls menu; this is not a benchmark of the override.

UC_PC_CONTROL_OVERRIDE=ON (under UC_RENDERER_PERF=ON) now supports:
- UC_PC_CONTROL_ART: 349524-byte complete 256x256 RGBA8 mip chain.
- UC_PC_BACKSPACE_ART: 5460-byte complete 32x32 RGBA8 mip chain.
- F8: explicit live exact-fingerprint readback and replacement test.

The two opt-in files are independently validated for size. Original
textures are matched by dimensions and FNV-1a fingerprints of captured
base-level RGBA pixels, not transient renderer IDs. The new independently
drawn keyboard panel and Backspace icon are test assets. The original
FNG labels and lines remain unchanged, including duplicate pedal
callouts and the unused shoulder button. The B icon can be shared by
other menus; a global replacement is intentionally opt-in and does
not constitute input-device-aware prompt switching. Neither replacement
is enabled without its corresponding environment variable. Unset both
variables and restart to restore controller artwork. Do not commit
original captured images or translated code.

V2 artwork mip sizes and ZIP integrity checked locally. Source update
read back and checked for expected hooks and dimensions; full Windows
compilation and new B-icon visual test are pending. The first V1
diagram replacement is owner-verified; V2 is a separate visual test.
