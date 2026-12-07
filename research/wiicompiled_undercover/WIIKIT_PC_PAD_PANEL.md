# Baked PC controls panel pilot

Owner-approved fixed-preset alternative to repositioning every original
FNG callout. Retain the live garage, original UI title, Done prompt,
screen state and navigation. The owner trace contains 234 distinct
object identities: 16 candidate action labels and 185 candidate line
objects are explicitly allowlisted, leaving 33 other identities alone.
The line identities match five repetitions of 37 objects. Scope is
FeControllerConfig_Rev.fng in control; this does not prove each object
is owned by that package or visible, so visual testing is essential.

The independent transparent art uses a 1024x512 RGBA8 base image
(2097152 bytes) and an explicit button/action legend, rather than
overlapping pointer lines. It covers the implemented MW driving
bindings only; no discrete look-back, map/SMS or shifting claims.
English baked labels, simplified stylized controller illustrations.
Files undercover_pc_panel_ps4.rgba and undercover_pc_panel_xbox.rgba
go in C:\UC-private. Existing prompt packs remain separate.

Build UC_PC_PAD_PANEL=ON, UC_PC_CONTROL_TEXT=ON,
UC_PC_CONTROL_OVERRIDE=ON, UC_PC_MW_PRESET=ON, UC_RENDERER_PERF=ON.
Launch explicit Xbox/PS4 profile with UC_PC_PAD_PANEL=1,
UC_PC_MW_PRESET=1 and existing prompt-art flags. Launcher validates
size, clears stale panel path and forwards selected panel. Default
builds and runs, keyboard and Classic unchanged. Unset UC_PC_PAD_PANEL
and restart to disable.

Exact captured Classic texture hash and dimensions gate replacement.
Fit the panel into the source alpha bounding box (alpha >=16) of
the original 256x256 atlas, then use a 1024-square GL texture with
the original level count and original texture ID. Consume the original
GX payload size, use existing ensure_tex and its cache invalidation,
generate alpha-weighted mip levels on upload. Original FNG UVs and
geometry unchanged. Alpha bbox does NOT establish UV orientation or
screen geometry; art may require rotation, placement or aspect changes
after Windows screenshot. The image substitution is shared wherever
the original content is reused. The guest suppresses candidate draw
calls only after a matched renderer upload and package identity check.
Readiness is a last-upload indicator, not GPU success verification or
proof of the active texture ID. First frame, alternate art instances,
texture lifetime and multiple controls variants need real validation.
F8 is not a panel replacement path; restart for this pilot.

Local validation: both generated RGBA byte counts, alpha extrema,
preview and ZIP integrity checked. Clang C++17 strict warnings and
ASan/UBSan tests passed for atlas bounding box, placement, invalid
inputs, all mip levels and alpha-weighted averaging. The exact
pc_pad_panel_hide.h was exercised against all 234 trace identities
(201 matches, 33 retained); this tests the selection logic, not the
visual meaning of each object. Tests ran locally. Header SHA256
5cd9028d91a40b384feafb1c765133694af9c9ef585c66d22fe65e982a191f1a;
hide header SHA256 66c63e39160a3a2dc1d16709bc71f8c2f8b878408f7be8307780b634d5e4d18c.
CMake integration source-reviewed, not compiled against actual Windows
sources. No original data or translated sources committed.
