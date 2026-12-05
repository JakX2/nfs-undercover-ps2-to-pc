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

## Cross-platform archive comparison (2026-12-05)

Owner supplied PS2_Porsche_Livery.zip, inspected directly in
the local sandbox. PS2 GLOBALB.BUN: 1671980 bytes, SHA256
70e4f433ab920ef07956ea3f73af556a75febc5593b7d10e759155da87e9a85f.
Wii GLOBALB.BUN: 5002204 bytes, SHA256 as above.
Walked top-level little-endian chunks with size bounds checks.

| Chunk | PS2 header offset | Wii header offset | Payload bytes | Comparison |
| --- | --- | --- | ---: | --- |
| 0x30220 (presets) | 0x127720 | 0x44DD20 | 379392 | byte-identical |
| 0x80034602 (part data) | 0xD5B38 | 0x3FC138 | 259076 | byte-identical |
| 0x30250 (additional customization data) | 0x184128 | 0x4AA728 | 10192 | byte-identical |

All 494 preset records (stride 0x300), not merely TOMPKO,
match exactly. Seven Porsche records in both, TOMPKO index478,
all 768 bytes identical. HEROCAR name and all seven raw LE
0x610B85C3 occurrences occur in matching relative locations
in these three chunks. Do not attempt to restore the PS2 look
by switching to the same HEROCAR part or copying TOMPKO.
Neither platform has a nonempty 911GT2/VINYLS.BIN.
PS2 car TEXTURES.BIN 115648 bytes, Wii 116864; both use
CARTEMPLATETEXTURES_911GT2 and ten indexed texture entries.
Different platform formats prevent inferring content equality
from byte comparisons. Geometry also differs, expected for
different platforms; UV compatibility not established.

Wii CARS.7z contains the shared banks, now privately extracted:
- CARS/PRECOMPVINYLS/PRECOMPVINYLS.BIN: 9910784 bytes,
  SHA256 2370aa1487220e58ad983ea039642b7301df2f950cb8ee15b264c5e5d2abec7f.
  One TPK root 0xB3300000, named PRECOMP, 87 distinct keys in
  0x33310002 (8-byte entries) with 87 24-byte index entries
  in 0x33310003. Simple candidate hashes HEROCAR, TOMPKO,
  911GT2 and tested name combinations do not match these keys.
- CARS/VINYLS/VINYLS.BIN: 5369856 bytes,
  SHA256 f1aff4155377ceaa6bb98323461e7746b81855958fc522b41667a6f7bee7755a.
  817 bounded top-level 0x8003CE00 chunks with 817 type-zero
  padding chunks. No raw HEROCAR name or LE hash in either bank.
  Mapping and payload semantics remain unresolved.
- PRECOMPVINYLSLOWREZ.BIN is empty in this Wii archive.

Next needed: owner PS2 equivalents of the two shared banks
(and nonempty low-resolution bank if present). Compare keys
and matching resources; investigate original precomputed-vinyl
lookup and platform-specific palette/UV/texture handling.
The PS2 GLOBALB.BUN also contains a PSX2VINYLPALETTEFIXUP
texture name; that is a lead, not proof of cause.
No source art decoded or livery override implemented yet.
No runtime edits, rebuild, or Windows test needed for this audit.

## Shared vinyl banks: exact HERO resource found (2026-12-05)

Owner supplied the requested PS2 shared archives. Local byte inspection:
PS2 VINYLS.BIN 5369856 bytes, SHA256
a1f70acd2abb0357252208082cf07c854f3dc6d14d975ae907a2dbdbbe0ff8be.
PS2 PRECOMPVINYLS.BIN 2438400 bytes, SHA256
39cc19661ff35d0a8afce87f0aa0c51e12ab43cb58ab5cc92a8612f29e1e335e.
PS2 PRECOMPVINYLSLOWREZ.BIN 974144 bytes, SHA256
c0589faee6650e37fd2826aa21e17750989fc42674c53112fd84476198914635.

Generic VINYLS.BIN has the same size as Wii and differs at only
91 byte positions, in leaf chunks 0x3CE0A (32 bytes) and
0x3CE0C (59 bytes). The exact semantics of these differences
are unknown. Do not copy the shared bank globally.

Both high-resolution PRECOMP TPKs have 87 matching keys and
matching decoded names. Low-resolution PS2 has 87 additional
entries, with some names truncated. The metadata is at the
END of the decoded block sequence, not the beginning. All
261 indexed entries were checked for contiguous destination
coverage; first and last blocks were decompressed using an
exploratory Python port of the existing HUFF/JDLZ decoders.
The stored hash in the metadata matches the index key.
All blocks of the three HERO resources were decompressed.

| Bank | Name | Key | Offset | Stored bytes | Decoded bytes |
| --- | --- | --- | --- | ---: | ---: |
| Wii high | GENERIC_HEROCAR | 0xEA79421F | 0x55B700 | 208756 | 1048804 |
| PS2 high | GENERIC_HEROCAR | 0xEA79421F | 0x15EDC0 | 13212 | 263376 |
| PS2 low | GENERIC_HEROCAR_LOWREZ | 0x251F0F81 | 0x87F80 | 18416 | 66768 |

Wii high: 512x512 x4 bytes, then 228 bytes metadata.
PS2 high: 512x512 x1 bytes, 1024-byte palette, 208 bytes metadata.
PS2 low: 256x256 x1 bytes, 1024-byte palette, 208 bytes metadata.
Wii pixel plane visually reconstructs with GX 4x4 RGBA8 AR/GB
planes. PS2 indexed planes visually reconstruct with the tested
8-bit unswizzle and CLUT bit3/4 permutation. Alpha conversion
candidate is min(255,2*a). PS2 high palette is entirely grayscale,
alpha 0..128; PS2 low has 205 non-grayscale entries and a visibly
different layout from high. Wii high displays the blue BMW-style
artwork. PS2 high shows a different monochrome mask. The PS2
screen's red/black appearance is NOT reproduced simply by
compositing the decoded grayscale image. Need original PS2
palette/material semantics and a verified menu-specific selection
path before declaring faithful conversion. Low and high must
not be treated as interchangeable.

New original-free vinyl_layout.py implements these byte-layout
helpers on already decompressed planes. test_vinyl_layout.py:
four unittest methods passed locally, including random round
trips (4x4,8x12,16x16,256x256,512x512), known AR/GB planes,
palette permutation/alpha, invalid lengths and dimensions.
Additional local checks: address bijection at 16x16,32x16,
32x48,256x256,512x512; both actual PS2 decoded resources
matched independent NumPy candidate conversion byte-for-byte;
Wii source tiled plane round-tripped exactly. These checks do
not establish PS2 renderer material equivalence, or a supported
runtime texture override. No source artwork or decoded planes
committed. No launcher or runtime changes.

Next: validate PS2 high/low selection and palette/material
combination (including PSX2VINYLPALETTEFIXUP), then isolate
the menu Porsche override rather than replacing shared HERO
for BMW and career presets. All requested banks now available;
no further owner uploads needed for the bank comparison.

## Owner-local visual probe (2026-12-05)

A separate test bank can be constructed without changing offsets of
any other resource. The verified Wii HERO resource has a 208768-byte
allocation (208756 originally used plus 12 zero padding bytes).
All other records and root/data chunk sizes are retained. The new
build_hero_probe.py checks both pinned input bank SHA256 digests,
index extents, wrapper destination coverage, source offsets, names,
key and decoded dimensions. It converts the PS2 high-res indexed
plane using the previously tested layout helpers. Explicit modes:
black = RGB zero with decoded PS2 alpha; source = decoded palette
RGBA unchanged. Black is a material hypothesis, not a faithful
PS2 color proof. PS2 high palette and low-res texture differ; only
high is used. It preserves the entire Wii 228-byte metadata tail
and original destination block partition/order, encodes new JDLZ
blocks, verifies all block round trips and complete rebuilt decoded
resource, and changes only target slot bytes and its packed length.
File size remains 9910784. Output file must not already exist.

Local synthetic encoder tests: 33 inputs (random, zero, repeating
ABCD for 11 lengths 1 through 32768) passed the independent exploratory
Python decoder. Both real banks were decoded and rebuilt using that
same decoder callback; new resource decoded bytes matched exactly;
all unrelated archive bytes were checked. The public CLI calls the
existing ea_resource_cli_v11; subprocess integration not executed
in this session. Actual Wii guest acceptance still unverified.

| Probe | Packed resource bytes | Whole bank SHA256 |
| --- | ---: | --- |
| black | 42076 | 536346def0cb109e403635e85011daa46fff7326945c7fbdbdcda1189228c990 |
| source | 98900 | 795ff74ad88188904a84a6c5f6b2c02b4ba1438424aec42be37aff456dea50a9 |

Owner-only black probe supplied privately for main-menu comparison.
Do NOT commit either bank or ship the probe. It replaces the shared
HERO texture, so other cars/presets may be affected in this test
copy. Use a disposable extracted disc directory and save, or back
up original bank outside game path before swapping and restore it
after a menu-only test. No executable rebuild needed. Compare
front-end Porsche against PS2 reference; verify original restored.
No proof yet that runtime consumes this particular bank instead
of a cached or duplicated resource; no launcher integration.
Final feature requires verified scoped selection, original fallback,
and isolation of shared texture users.

## Renderer upload probe instead of disc archive swap (2026-12-05)

Owner confirmed that native boot reads NFS/ZDIR.BIN and
ZZDATA0..3.BIN, not loose CARS files. Owner requested reuse
of the keyboard artwork override. Do not modify the disc
archives. Supersedes the loose-bank test instructions above.

The original Wii HERO plane was decoded to linear 512x512 RGBA8.
The pinned upstream WiiKit gxtex_decode(6,512,512,...) produces
byte-identical output to the offline layout helper. Checked
locally under Clang ASan/UBSan.
Original linear plane FNV-1a64 e43bdc28271ddfa8,
SHA256 deea342b3795bbef43b180093042d97b50f4e7c7e028cfd76752140059071b67.
Black-mask probe linear plane FNV-1a64 5e64d122ad81ca8d,
SHA256 3ed4c4dfb556d3c7634d5ef3c8c1650f8de93d297c28e06d5640ce288fab6de9.
Private replacement size 1048576 bytes. No pixels committed.

pc_hero_probe.h selects only exact source FNV, 512x512,
single mip level and sufficient record bytes; validates
replacement length and FNV, missing/malformed => original.
Reuses existing VC_TEXUP artwork substitution in
pc_control_override.cmake (UC_PC_CONTROL_OVERRIDE=ON).
Existing keyboard selection runs first; original record
pointer advancement and GL cache behavior unchanged.
No F8 live mutation, no guest memory writes, no disc writes.
Disabled unless startup UC_PC_HERO_PROBE path is provided.
Launcher -HeroProbe FILE opts in for that session only;
normal launches clear inherited probe variable. No INI changes.
A match logs UC_HERO_PROBE matched texture id=... levels=1.
Exact source match with unsupported mip count logs fallback.
No match does not prove the bank is unused: original upload
could be transformed/composited before reaching VC_TEXUP.
If so use existing F9 capture before any broader matching.

Helper actually compiled with Clang C++17 -Wall -Wextra -Werror
and ASan/UBSan; 192 cases plus changed/null source checks
passed in each of six separate processes (disabled, valid
private file, missing, wrong contents, truncated, oversized).
No full generated renderer or Windows build executed in this
session; CMake and launcher edits source-checked only.
The shared replacement is NOT scoped to menu Porsche yet.
Menu-only visual experiment with disposable save; restart
without -HeroProbe to restore original. Black-mask colors
and actual upload match not yet verified.

## Windows upload confirmation and inverse-alpha probe (2026-12-05)

Owner screenshot and log confirm native main-menu replacement at x3:
UC_HERO_PROBE matched texture id=00000040 levels=1.
The original red/blue Wii pattern changes to red with black hood
and side inserts. The supplied PS2 reference instead has red hood
center and black front bumper. This proves renderer upload replacement,
not PS2 visual fidelity. The current mask polarity is a candidate
explanation; material and UV differences remain possible.

The inverse probe preserves zero RGB and replaces each alpha with
255-alpha, using the previously verified 1048576-byte black plane.
FNV-1a64 59cd8ca4b6ff108d,
SHA256 167924a82a3de3ed86176750b8603c11f9e0332c0d23f1fddb991258ae7c9ea1.
Both exact replacement hashes now accepted; mode logged once on load.
All original source guards retained. Correct misleading duplicate
UC_CONTROL_ART match log when only HERO replacement selected.
No launcher argument changes. Inverse plane supplied owner-private.
Clang C++17 ASan/UBSan with -Wall -Wextra -Werror: 192 cases per
process, seven processes (disabled, black, inverse, missing, wrong
contents, truncated, oversized), 1344 cases plus changed/null
source checks passed. CMake log edit source-checked only.
Windows rebuild and visual comparison pending. Still shared texture,
not final menu-scoped selector. No proprietary assets committed.

## Owner inverse-mask visual validation (2026-12-05)

Owner supplied main-menu screenshot after the inverse-alpha test.
Red hood center and door panels, dark fenders and front bumper
are visible; the polarity is consistent with the earlier PS2
reference description. This is a successful visual probe, not
pixel-exact PS2 material/lighting equivalence. No accompanying
inverse-specific log was supplied. Keep inverse as the preferred
candidate. Remaining acceptance work: isolate menu Porsche from
shared HERO users, verify repeated frontend transitions and
original fallback, then expose the persistent launcher choice.
No runtime code or private artwork changed in this validation.

## Persistent platform artwork selector (2026-12-05)

Owner approved treating the PS2 artwork as a shared platform variant,
rather than adding unproven menu-Porsche-specific hooks. Retain Wii as
the compatibility default. The shared HEROCAR effect on any other
consumer remains an explicit tradeoff; unused BMW preset entries
alone do not establish active gameplay consumers.

Launcher adds Porsche 911 GT2 livery (restart), Original Wii (red/blue)
and Original PS2 (red/black), mapped to strict startup INI
porsche_livery=wii|ps2. Missing key defaults to Wii. Save uses existing
atomic INI update. Normal launch clears inherited UC_PC_HERO_PROBE;
explicit -HeroProbe remains a research override, taking priority.
PC runtime uses saved setting and owner-local
porsche_hero_inverse_probe.rgba in working directory (launcher root).
Only the verified inverse hash is accepted in persistent mode.
Absent, short, oversized, wrong or old black-mask data falls back to
original. Launcher warns for missing/invalid SHA256 and preserves the
requested setting; runtime independently checks size and FNV.
Original upload identity and single-level guards unchanged.
Requires existing UC_PC_HOST and UC_PC_CONTROL_OVERRIDE build options.
No changes to ZZDATA or saves; private texture stays outside git.

Helper and test compiled/run locally with Clang C++17 ASan/UBSan,
-Wall -Wextra -Werror. Ten process runs, 192 cases each plus changed/null
checks: disabled with/without file, persistent valid, missing, short,
oversized, original pixels, old black file, both explicit research
variants. All passed. Updated settings parser tests included;
settings/launcher/CMake changes source-reviewed only at commit time.
Windows rebuild, INI save/reopen, both visual choices, missing-file
fallback and career smoke test still required. No claim of full
release validation or pixel-exact PS2 lighting.

## Owner persistent selector validation (2026-12-05)

Owner reported that the persistent launcher integration from 69367d9
worked on Windows. This closes the initial implementation milestone;
separate evidence for both saved selections, missing-file fallback on
Windows, repeated transitions and career regression testing was not
provided. Shared platform artwork is intentional. Keep original Wii
default and private PS2 replacement file outside git. No code change.
