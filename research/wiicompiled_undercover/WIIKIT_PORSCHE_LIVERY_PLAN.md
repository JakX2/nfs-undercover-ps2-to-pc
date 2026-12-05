# Porsche 911 GT2: original Wii / PS2 livery selector

## Verified Wii evidence (2026-12-05)

Owner debug customization screenshots show the original red/blue
Porsche with CarName 911gt2, BASE model identifier 0xD664B821.
VINYL_GENERIC entry 13/28 shows HEROCAR / 0x610B85C3.
Browsing an entry alone does not prove that entry is applied.
The PS2 menu screenshot shows a different red/black design.
TCRF revision 2001126 reports this version difference:
https://tcrf.net/index.php?title=Need_for_Speed:_Undercover_(PlayStation_2,_Wii)&oldid=2001126

Local checks on owner-provided Wii CARS.zip: 911GT2/VINYLS.BIN
and COP911GT2/VINYLS.BIN are empty. This rules out a nonempty
car-local vinyl package in those particular files, not shared
textures or references in other archives.

Extracted owner GLOBAL.7z with libarchive and scanned original
GLOBALB.BUN, SHA256
ae2ca0d324d563a0d3d3b9b6930159dfcdd6fa6714256572b0c8a116411b8409.
LE top-level chunk 0x30220 at 0x44DD20, payload size 0x5CA00:
494 candidate records at stride 0x300, starting at 0x44DD28.
Car and preset strings at record+8 and record+0x28 respectively.
HEROCAR string occurs at 0x3FD69C. Uppercase EA multiply-33
hash with seed 0xFFFFFFFF computes 0x610B85C3.
Seven records have car 911GT2:

| Record start | Preset | LE word at +0x1D8 |
| --- | --- | --- |
| 0x44EF28 | 911GT2_TB_MC | 0 |
| 0x457328 | CHASE_GT2 | 0 |
| 0x466328 | DJ02_DRAW | 0 |
| 0x479B28 | MP_911GT2_Blue | 0 |
| 0x48A928 | PORSCHE_911_GT2 | 0 |
| 0x499328 | SB_02DRAW_911GT2 | 0 |
| 0x4A7728 | TOMPKO | 0x610B85C3 |

The same word occurs at +0x1D8 in BMWM3GTRE46_CROSSCHASE
(0x450728) and M3GTRCAREERSTART (0x476B28). This supports
HEROCAR as a shared Wii vinyl, not a verified PS2 replacement.
TOMPKO is also present in original DOL at file offset 0x61C718,
and in GAMEPLAY.BIN and FE_ATTRIB.BIN. This is a useful candidate
for the original preset lookup; its menu-specific callsite and
the field's complete semantics still need verification.
Do not globally replace the shared hash or patch a disk offset
as though it were a guest address. Compressed and memory-file
resource paths also exist.

## Plan

1. Compare owner PS2 GLOBALB.BUN (or compressed equivalent)
   and the matching 911GT2 textures/vinyls against the Wii.
   Locate the equivalent named record by parsed chunk and
   preset name, not identical offsets; determine whether the
   difference is a part hash, texture content, paint, vinyl
   transforms/colors, or a combination. Identify source
   texture bank if shared. No exact PS2 asset available locally
   for this comparison yet. Drive search found the PS2 GLOBAL
   and CARS/911GT2 folders but returned no visible child files.
2. Locate original frontend preset construction/lookup and
   confirm which preset creates the menu car. Preserve game
   paths for career, AI, garage and multiplayer.
3. If the Wii has compatible PS2-style art, use only a
   verified frontend-specific preset field override. Otherwise
   convert owner-provided PS2 art offline into Wii-compatible
   format or an existing host texture override format, including
   UV, palette, alpha and mip validation. Use a scoped resource
   identity, never replace shared HEROCAR globally.
4. Add startup-only strict INI option porsche_livery=wii|ps2,
   original Wii default, in pc_settings.h. Integrate both
   choices in undercover_launcher.ps1 config load, allowed
   values, save and child launch; log effective choice. For
   absent or invalid optional asset, visibly warn and use Wii.
   No UI advertised as functional before the override is proven.
5. Verify menu-only hook, matching original record, bounds and
   expected values; fallback to original on mismatch. Apply on
   guest/frontend thread using the original game loading path.
   Do not mutate original data files or existing saves.

Conceptual pseudocode (not implemented):

    preset = original_frontend_preset_lookup()
    if choice == PS2 and verified_menu_context(preset):
        if validated_ps2_override_available(preset):
            preset = frontend_only_copy_with_override(preset)
        else:
            report_fallback_once()
    return preset

## Acceptance checks

Default Wii visual unchanged; PS2 option matches reference
from same camera; return to main menu repeatedly; no unexpected
changes to BMW shared vinyl, garage, career, other Porsche
presets or saves; missing/bad override safely returns Wii.
Compare both options after restart. Owner-only source assets;
publish independent tools and documentation, not original
textures, binaries or derived game code.

No runtime edits, no build required. Current evidence is
offline structural inspection and owner screenshots; not
a confirmed PS2 ported livery or a completed launcher selector.
