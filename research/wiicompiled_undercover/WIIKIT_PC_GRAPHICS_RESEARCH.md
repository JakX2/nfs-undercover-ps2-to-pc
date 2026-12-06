# PS2 graphics fixes compared with RX9E69 Wii (2026-12-04)

## Identity and provenance

PeterDelta's patch collection:
https://github.com/PeterDelta/PCSX2/blob/main/patches/SLUS-21801_7029F4DB.pnach
(blob e545ea168bfc17003baf60adc36db02ca72094a8).

Private owner-supplied executable identities:
- SLUS_218.01: SHA256 6c53252622348ee5981685420a27e6914e02757e739945f583940b8c35814646.
  XOR of all little-endian 32-bit file words = 7029F4DB (PCSX2 game CRC;
  not conventional CRC32). ELF32 MIPS. File load address 00100000,
  offset 1000.
- NfsMWRelease.elf: SHA256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0.
  ELF32 big-endian PPC with original symbols and relocation records.
  No original executable or translated game code published.

| PS2 patch | EE address | Original | Replacement |
|---|---|---|---|
| 16:9 cropping | 006533b0 | 3f59999a (0.85f) | 3f400000 (0.75f) |
| Remove blur | 0065ca7c | 00000001 | 00000000 |
| Disable speed effect | 0043a8c0 | 10a0003c | 14a0003c |

The last patch inverts a conditional branch in a routine copying a
92-byte record. It is not a verified equivalent of any Wii shader
switch. Do not blindly transplant these addresses or values.

## Wii native aspect behavior

The pinned WiiKit wiiboot passes explicit aspect through SYSCONF,
and sysconf_prepare sets VideoOptions.widescreen for host presentation.
The original game also reads SCGetAspectRatio (805310f4):
- eIsWidescreen (8035e44c) caches the result.
- __InitRenderMode (8016eb30) chooses the original render-mode data.
  At 8016eb9c it reads the aspect; at 8016ebb4 stores bWiiUserWidescreen.
  Its mode selection uses distinct 12-byte parameter records at
  8058a458 and 8058a464 (first float approximately 0.95 and 1.27).
- CreateViewMatricies (8016b4ec) uses render-mode and target-dependent
  aspect calculations, then builds two perspective matrices via
  C_MTXPerspective (8051c670).
- eRecalculateOthographicProjection (8016f498) has separate frontend
  widths; FEngHud::SetWideScreenMode (802000c0) sends package messages
  and invokes Minimap::AdjustForWidescreen or AreaMap equivalent.
- DALOptions::GetWidescreen calls eIsWidescreen.

Thus the existing 16:9 option activates original game logic as well
as the host's output aspect. It is not merely stretching a 4:3 image.
Whether original cropping, menu proportions or vertical FOV require
additional PC corrections still needs comparative screenshots. Do not
claim a verified Hor+ conversion or ultrawide support. Compare 4:3
and 16:9 at the same camera/location, separately assess circular HUD
elements, menus and vertical framing. SYSCONF override persists to
the owner-local NAND; select 16:9 explicitly to return to that mode.
The console option retains current SYSCONF.

The Wii 0.85f constant at 8070f39c is referenced by eDisplaySafezone
(8016e5dc), not established as the PS2 cropping equivalent. That
routine's initial guard reads TweakShowSafezone at 8070b728, a BSS byte
(initial zero). Only one static relocation references it. It is a
candidate to inspect, not proof it draws the owner's visible screen
border. No safezone or widescreen patch is applied.

## Implemented: optional original motion blur pass suppression

Wii eMotionBlurEffect (80171804) loads DrawSmear at 80171870
(80707448; initial integer 2). The function already returns 0 when
the value is not 2. One direct BL call was found in the complete
.text scan, at 8016a894 in eDisplayFrame, with the result unused.

pc_effects.cmake locates the translated owner and unique original
DrawSmear load inside the exact function boundary. With UC_PC_HOST=ON
it applies uc_pc_smear_mode to the loaded register only. No write to
guest memory or original graphics global; no replacement shader or
gameplay state modification. On preserves all original values. Off
selects the game's existing return-0 path. This suppresses the
entire identified motion-blur pass, not just Speedbreaker. Other
postprocessing or speed effects may remain.

The atomic host setting is initialized by the motion_blur INI
setting (on by default, accepts on/off only). F1 can toggle it at
runtime; no persistent write by the dialog. Changes apply at the next
motion-blur invocation; queued frames can delay visibility and an
off/on transition could expose stale effect history. Launcher edits
the INI and retains other settings. F11 remains the fullscreen
shortcut. F1 now displays actual EFB dimensions and offers motion
blur rather than a redundant fullscreen button.

Validation:
- Exact ELF identities, PS2 game CRC, original patch words, Wii
  symbol/relocation records, original guard, and direct caller checked.
- Clang C++17 ASan/UBSan tests passed for the exact committed
  pc_effects.h and test_pc_effects.cpp (on/off and restoration).
- Exact committed CMake patch configured and built a synthetic
  translated owner; cross-translation-unit toggling passed;
  deliberately altered load anchor rejected.
- Exact committed pc_settings.h passed local sanitizer parser tests
  (default, on/off, invalid, duplicate, empty).
- Exact committed graphics header passed mock SDL sanitizer tests
  covering blur toggle, window resize, VSync and cancellation.
- Full Windows compilation, actual visual effectiveness, on/off
  restoration artifacts, performance and updated launcher behavior
  remain unverified. No claim that the PS2 speed effect or proper
  widescreen cropping patch has been ported.

Owner's previous launcher and F1 screenshots establish that their
initial versions open and the game renders. All new changes should
be tested in the existing Windows build before alpha release.

## Speedbreaker tint option

RX9E69 SpeedBreakerColour at 80569a08 holds RGB additions (0.2, 0.1, 0.0). Mode 16 of UpdateColourCube selects this treatment. IVisualTreatmentPlat::Update loads its visual factor at 80184fc8; nonzero selects mode 16, zero selects ordinary mode 19. The optional native patch changes only the loaded comparison operand when disabled, allowing the original SetCubeEffect mode-change machinery to regenerate the cube. Stored visual factor, special/pause paths and gameplay state are untouched. INI speedbreaker_tint=on/off defaults on; launcher has both blur and tint settings, F1 toggles tint instead of blur, F11 unchanged. Combined synthetic translated shard built with Clang 17 ASan/UBSan and strict warnings. Mode selection, restoration, independent blur, unchanged factor, pause bypass and INI parsing passed. Committed patch/header match tested files. Actual Windows compile, color appearance, transition timing and updated launcher/dialog remain unverified. No proprietary assets published.

## Speedbreaker owner validation

On December 4, 2026 the owner reported that the Speedbreaker tint toggle
worked in Windows gameplay. This confirms visual effectiveness by owner
report; no separate quantitative timing, physics, or performance regression
test was supplied. Keep the independent default-on option and F1 toggle.

## Single-player widescreen HUD positioning experiment

The owner verified the nine-button prompt pack and requested moving the
HUD outward. Original owner-supplied INGAMEHUD1P.BUN (114376 bytes,
SHA256 b5ace4ed40f91719b296253ddcbfbcffb85356369d40f6df802b5525c8c024fb,
decoded file FNV-1a b17aa6d5addbf813) contains HUD_SingleRace.fng.
Its two side-position groups (GUID e9dce / e9dc5, hashes 1603009e /
5d0101f1) have base X positions -226 and +208, with three position
script keys each, including original widescreen values -286 and +268.
The separate TRACK_MAP anchor (GUID e2991, hash 0f365871) has base
X -194 and four position script keys. Its constructor supplies the
minimap's cached X at 801ee1bc; UpdateElementArt and RenderCallback
consume that center. AreaMap similarly reads its registered map
object center at 80201d40. Do not separately offset the dynamic
race-marker group: icon positioning already uses the map center.
All thirteen fields are adjusted in lockstep; vertical coordinates,
scale, rotation, texture data and projection are unchanged.

New startup preference hud_position=original|wide|edge. Original
is default. Wide adds 24 UI units outward on each side, Edge 40.
These are experimental chosen margins, not measured screen-pixel
distances. The disc-read overlay activates only with actual boot
widescreen mode, RX9E69 disc ID, exact file path suffix, length,
full content fingerprint and all expected original field values.
The patched copy is held in host memory, with only successfully read
bytes replaced from it. Original extracted files and save data are
not written. A mismatch retains original layout and logs it.
The existing launcher exposes the setting; restart required.
No split-screen, ultrawide projection or HUD scale implementation.

Validation: inspected exact ELF and original single-player HUD
package records, static position fields, position scripts and
original minimap constructor/update/render center loads.
The exact committed helper and test compiled with Clang C++17
-Wall -Wextra -Werror and ASan/UBSan, using the owner's actual original
BUN as a private input. Both margins, all thirteen values,
unchanged other bytes, fragmented reads, invalid offsets, wrong
file size/content, reapplication rejection and path variants passed.
The exact committed settings header passed default, both presets,
original, invalid and duplicate value tests with sanitizers.
All four sequential host boot anchors and the unique disc read
anchor match the pinned WiiKit sources; the widescreen assignment
precedes boot_disc. Launcher source reviewed. Full Windows build,
runtime overlay activation, appearance, map marker alignment, HUD
clipping and event-specific layouts remain unverified. No original
game data published.

## Next audio investigation

GenNextMusicTrackID__15SFXObj_PFEATrax (8014d670) selects tracks from
24-byte records at m_EATrax (8062aa78, 48 bytes total), indexed by
object+724. It uses eligibility bitmasks, random choice and a
per-profile mapping of track index to playable ID. UpdateParams
calls GenEATraxState and stores its result at object+724. These are
starting points for determining where district-specific track
eligibility or music transitions originate. No evidence yet that
district choice is represented directly by this index. Do not
force the index or disable all transitions: preserve menu/race/
pursuit state and the player's song preferences. No music patch
applied in this milestone.

## HUD activation diagnostics, revision 2

Owner tested Wide and Edge with no visible movement. hud-test.log confirms RX9E69, 16:9 and x3 renderer but contains no UC_HUD_LAYOUT line. Previous logging was behind the combined path/length/aspect/ID guard, so this cannot establish which condition failed. Relaxed directory matching to exact case-insensitive basename, with both slash styles, keeping full file length, content fingerprint and expected field guards. Added boot preference/aspect logging, disc table candidate count/path/size, and first matching read guard diagnostics. No position values changed. Updated exact committed header (c08fc48d2f03717ff2a99ed57c808e7f9a7d3162) passed local Clang ASan/UBSan tests against original BUN, including alternate directories, bare basename and false suffix rejection. Both disc anchors and all boot anchors checked against pinned source. Full Windows build and actual activation remain unverified. If no candidate is read, investigate alternate archive or runtime object layout instead of increasing offsets.

## HUD revision 3: resource loader rather than disc file overlay

Owner hud-revision2.log confirms boot margin=40 and widescreen=1,
disc candidates=0 on both disc opens, and reads of NFS/ZDIR.BIN
and NFS/ZZDATA0.BIN through ZZDATA3.BIN. The extracted BUN is not an
individual FST entry; the previous disc overlay cannot reach it.
Remove that generated disc.cpp replacement rather than broaden its
matching to arbitrary archive offsets.

The verified original ELF contains Global\\InGameHUD1P.bun and
ResourceFile::LoadResourceIfFileTransferFinished (802d5038).
The ResourceFile constructor (802d4c40) stores its allocated filename
at +28. The completion routine checks loaded state and outstanding
transfers, optionally decompresses with LZDecompress, then loads
the completed data pointer (+60) and length (+64) into r3/r4;
r30 retains ResourceFile*. At 802d5100 it invokes
EndianSwapChunkHeadersRecursive before LoadTempPermChunks.
Patch that unique original callsite, keeping the call and PPC
context unchanged. The bounded guest-memory helper checks the
case-insensitive basename, 114376-byte length, exact FNV-1a and
all thirteen original little-endian fields before writing just
52 bytes in the completed buffer. Existing 16:9 gate and launcher
settings are retained. The selected resource logs patched or
identity mismatch; no archive files or saves are written.
No further coordinate changes.

Validation: original ELF and private BUN SHA256 verified; disassembled
constructor, allocation and completion functions. Exact committed
helper and test built with Clang 17 strict warnings and ASan/UBSan
against private BUN; both presets, repeat application rejection,
wrong resource name/size/content, unterminated filename and RAM
bounds passed. Exact committed CMake transformation configured and
compiled a synthetic translated function with sanitizer instrumentation;
cross-TU settings, original call and register preservation, both
presets and original/4:3 bypass passed. The full actual translated
Windows build, invocation for this specific resource and in-game HUD
appearance remain unverified. If this path does not see the package,
investigate the original FE loader rather than guess archive offsets.

## HUD revision 3: Windows owner validation

On 2026-12-04 the owner confirmed that the resource-loader HUD patch works and provided before/after free-roam screenshots. The minimap and heat indicator move left; the speedometer, adjacent indicators and rank multiplier move right. Tutorial messages also move left. The minimap road image and markers appear aligned; vertical positions and sizes appear preserved. This establishes visible free-roam operation, not exhaustive validation of both presets, races, pursuits, clipping, or alternate aspect modes. Keep Original as the default. No further position changes made.

## HUD revision 4: stronger Edge positioning

Owner requested wider and lower placement after verifying revision 3.
Retain Original and Wide unchanged. Edge now selects 64 UI units outward
and +24 Y units, instead of 40 outward and no Y offset. These are chosen
experimental values; the positive-down interpretation is supported by
the original map anchor and screen placement, but awaits Windows
visual confirmation. Verified the adjacent Y floats of all thirteen
existing X records against the private original BUN (unchanged SHA256):
left group Y=7, right group Y=50, independent map anchor Y=124,
including every existing position key. Validate all 26 fields before
writing. Wide writes only 52 X bytes, Edge writes 104 X/Y bytes.
Preserve scale, Z, rotation, other bytes, name/size/fingerprint guards,
16:9 gate and verified loader callsite. Tutorial messages share the
left group and may also move downward; no speculative child correction.
No new launcher option or INI migration required.

Validation: exact committed header, parser and both resource tests
matched locally tested Git blob hashes. Clang C++17 -Wall -Wextra
-Werror ASan/UBSan tests against the private original BUN passed for
both presets, all field values, unchanged bytes, rejection and bounds.
Settings parser test and synthetic translated owner CMake integration
using the unchanged committed transformation passed, including original
and non-widescreen bypass and original call preservation. Full Windows
build, visual vertical direction, clipping, race/pursuit layouts and
new map alignment remain to be tested. No original archives modified.

## HUD revision 5: bottom margin refinement

Owner screenshot confirms revision 4 moves both HUD groups outward and downward in free roam. At the owner's request, Edge retains 64 horizontal UI units and increases its downward offset from 24 to 32. Original and Wide remain unchanged. The existing resource identity checks, aligned minimap anchor and 16:9 gate are unchanged. Updated the explicit Y expectation in the fixture test and the settings comment. Source changes reviewed; this revision's fixture tests and Windows visual result are pending. No new launcher setting or asset changes.

## 2026-12-06: optional vignette-off probe

Owner screenshot shows a visible rectangular screen-edge boundary. This may be the Vignetting frontend effect but has not been proven. Owner requested a toggle as well as future sizing correction. Pinned private ELF SHA-256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0 verified. Vignetting::Setup at 801C9028 (152 bytes, original instruction SHA256 017474be93fe31864eb9591e2eac7a6eb97044ff3d9b46a5b8585a00f88bc5cd) finds object 93AB61D1 in Vignetting.fng, then selects script 7A6FDCD0 for aspect value 1 or 0000EF68 otherwise. Both scripts' geometry is still unverified. FE::Object::SetVisibility at 801A73A8 sets flag bits 02400001 on object+28 when passed false. New opt-in UC_PC_VIGNETTE CMake option defaults OFF. When built, startup environment UC_PC_VIGNETTE=off hides only the verified object returned by the original FindObject at 801C904C. Require aligned bounded RAM and matching object hash; preserve other flag bits. Set r3 to zero only on successful hide so the original null branch skips aspect script setup and retains original epilogue. Other environment values leave original behavior. One successful hide diagnostic. No asset edits, global aspect or screen-effect changes. May not address the photographed rectangle or later script visibility changes. Full viewport resizing, persistent INI/launcher control and live F1 toggle are not implemented. First test with off, then original in same menu and free roam; compare corners and HUD, report UC_VIGNETTE line. Exact committed helper/CMake/test blobs 6c504c0d1da8e40a39e32100ac27093a031777eb / 91144e112079249b69f32ddb4959bffcefdd9482 / c351ce774d5576b45f72c7e3f70b7f9a4efef3f0 passed local C++17 Clang -Wall -Wextra -Werror ASan/UBSan tests, including wrong hash, null/misaligned/out-of-range object, flag preservation and repeated hide. Actual CMake hook compiled with a synthetic callsite fixture, passed original, off, invalid env and compiled-out modes. Actual generated game translation anchor is not validated here; Windows build and visual test pending. Public release unchanged.

## 2026-12-06: launcher persistence and rejected vignette-only hypothesis

Owner reports both distance dropdowns reset to 1 after reopening launcher. Save-Config collected and validated both controls but its hardcoded append list omitted scenery_distance and traffic_spawn_distance. Existing keys were updated correctly; older INIs without those keys never gained them. Replace the append list with all validated changes.Keys in sorted order, retaining the existing seen-key checks, unrelated lines, UTF8 encoding and atomic file replacement/backup. Source audit confirms 14 controls, exactly two absent from the previous append list. New test_launcher_settings.ps1 invokes the actual Save-Config function extracted through PowerShell AST, with mocked selections and temporary old INI; tests insertion, update, repeated save, duplicate avoidance and preserved comments/other keys. PowerShell unavailable in the analysis container: source audit passed, actual PowerShell regression test and Windows reopen verification pending. Launcher-only change; no native rebuild needed.

Owner test of the vignette-off probe logged UC_VIGNETTE hidden object=93AB61D1 but the screenshot still contains the rectangular edge. Therefore the setup-only hide is insufficient. Pixel-gradient check of the two owner-private 1920x1080 gameplay screenshots identifies the same inset at approximately x=26..27 and y=19 on the top/left, with right and bottom edges near x=1889 and y=1056. The stable boundary argues against a random geometry glitch but does not identify its source. Original ELF confirms eMotionBlurEffect captures EFB via CaptureEFB at 80171D88 and submits ePoly via eViewPlatInterface::Render at 8017216C. eDisplayFrame calls eScreenAlphaReplace at 8016ADD0 using rectangle dimensions derived from local values; no evidence yet that this pass is the visible boundary. Vignetting::Setup has multiple original callers, so a later object visibility change is another possibility. Keep the existing opt-in probe for isolation. Next owner test: vignette off with motion blur off using F1, compare stationary and high-speed screenshots; if still present, inspect the frontend object's render-time flags and effect pass rectangles separately. No additional vignette rendering patch, resizing or permanent toggle in this revision. Public release unchanged.

## 2026-12-06: motion-blur isolation and coverage pilot

Owner confirmed the inset rectangle disappears with motion_blur=off while the earlier vignette hide remains enabled. Screenshot at 237 km/h retains speed streaks. This establishes that the motion-blur path contributes to the artifact in the tested configuration; original vignette with blur off remains an independent control. Latest owner log confirms both distance factors 2.00; it does not demonstrate settings persistence after multiple launches. F1 screenshot showed missing blur control and clipped labels. Commit 76fda3d restores the live blur toggle and groups display/effect actions into smaller submenus. Actual SDL/Windows menu verification remains pending.

Reverified owner-private ELF SHA256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0. eMotionBlurEffect (80171804) invokes CaptureEFB at 80171D88 with a 320x240 destination; CaptureEFB doubles source width/height for that call, producing a 640x480 capture. Do not enlarge or reallocate capture buffers blindly. The effect constructs a four-vertex ePoly at SP+72; positions have stride 16 (XY at +0/+4), UVs at poly+64, colors at poly+128. At 8017216C it calls eViewPlatInterface::Render (8016D5D4) with r3=view, r4=poly, r5=texture, r6=103; r24 is stage, r19 subpass. Render emits these vertex coordinates directly to GX. The original effect derives its rectangle from target origin/dimensions (view+80 pointer, target+12/+16/+20/+24) and displacement terms. eSetCurrentRenderTarget (8016B270) also uses those target fields for scissor, but uses +32/+36 for viewport extent. This is a plausible explanation for the inset border, not yet a demonstrated root cause. SmearFeedback at 8070B7B0 can trigger a split subpass; useTweakablePoly at 8070B7B8 selects a special quad. Do not modify those globals or shared render functions.

Optional UC_PC_BLUR_COVERAGE CMake option defaults OFF and requires UC_PC_HOST. Integrated into existing pc_effects.cmake function transformation (unique expected draw-call anchor; fail configuration on missing/duplicate anchor). Runtime UC_PC_BLUR_COVERAGE=trace logs up to 24 primary-view original quad/target samples; =extend also attempts coverage correction. Unset/other values use original behavior with no guest reads or writes from the coverage helper. Guard on original effect 103, aligned bounded guest pointers, view ID 1, same current render target, subpass zero, non-tweakable mode, axis-aligned near-full rectangle, plausible dimensions and finite coordinates within 48 guest pixels of target edges. Extend the quad to the union of original and target rect (never contract it). Temporarily write eight XY words before the existing original render call, then restore exact original words after the call. Preserve UVs, colors/alpha, Z, original capture, speed response, split passes, and all other render effects. Retaining UV endpoints may slightly alter spatial mapping/blur appearance, so this is experimental. It cannot solve an independently inset scissor, viewport, or sampling issue, and it may skip some original passes. No new launcher selection, persistent setting or vignette resizing yet.

Actual local validation: exact Git blobs 8e2e7cc380114d8d43d01622d9455d87fa672681 (helper), f1e72855d348a784bf27eee8f127017717429802 (test), a036a0412f5ecbe4f2dcb3eba99e43b668f9e8c4 (CMake) tested with Clang C++17 -Wall -Wextra -Werror ASan/UBSan nonrecovering. Standalone tests passed finite/infinite/NaN, inset and already-covering rects, excessive displacement, secondary view, misalignment, wrong effect, split pass, target mismatch, tweak mode, malformed quad, XY-only write and exact restoration. Synthetic CMake/Ninja transformed function compiled and ran unset, trace, extend, invalid env and compiled-out modes; original render call retained, motion blur off gate retained, XY restored despite clobbered argument register. Altered draw-call anchor rejected configuration. Full Windows translation/compilation and visual correction not yet validated. Owner test: enable build option, enable motion blur in launcher, keep old vignette off for initial A/B comparison, use extend; compare screenshot and UC_BLUR_QUAD/UC_BLUR_COVERAGE log. Then compare original vignette with blur off to isolate it. If target bounds are already covered or edge persists, investigate actual GX scissor/viewport and texture-copy sampling rather than increase the 48-pixel guard. Public release unchanged.

## 2026-12-06: owner-verified motion blur coverage

Owner tested diagnostic revision 2730087 with motion blur enabled, UC_PC_BLUR_COVERAGE=extend and UC_PC_VIGNETTE=off. The log reports UC_BLUR_MODE mode=extend, UC_BLUR_GATE original=2 selected=2 and UC_BLUR_COVERAGE applied. First observed stage 0, subpass 0, feedback 0 quad was (8.50,8.17,629.24,468.91) against target (0,0,640,480), extended=1. Subsequent stage 1 through 4 samples already cover the target and report extended=0. Repeated stage 0 samples extend successfully. Owner screenshot at 177 km/h shows the rectangular boundary no longer visible, with motion blur and speed streaks present; owner confirms correction. This validates the coverage correction in the tested Windows free-roam configuration, not every aspect, internal scale, split pass, race or pursuit. The independent frontend vignette hide remained active and its standalone visual effect is not established. Scenery and traffic factors both logged 2.00; traffic center 130 -> 260. Keep original/off alternatives and existing guard logic; next integrate a persistent corrected blur mode in launcher and F1 menu, preserving existing on/off configuration compatibility. No runtime source, public build or proprietary files changed by this documentation update.

## 2026-12-06: corrected motion blur by default

The owner requested permanent integration of the verified coverage correction without another menu option. In PC host builds the UC_PC_BLUR_COVERAGE build option now defaults to UC_PC_HOST. Existing CMake caches retain their saved value, so explicitly configure -DUC_PC_BLUR_COVERAGE=ON when updating an older build. With the hook compiled in, an absent UC_PC_BLUR_COVERAGE environment variable now selects extend; explicit extend, trace and original remain available for comparison. Empty or unknown values fail closed to original. The existing motion_blur=on/off INI and F1 toggle are unchanged: off skips the effect before the coverage hook, on uses corrected coverage by default. No changes to the previously verified geometry, UVs, colors, capture, guards or restoration. Launcher label no longer says experimental. Vignette settings are independent and unchanged.

Validation: exact committed helper, CMake and test blobs 36d61de4ef7ca35fe26473ced4ac8e3e423f3d42 / b9dc7f563bb4eef4d78810df428ffecf4bf1713f / 0e1a72433bef6845700b5cd9dde51423f35a62f6 matched local tested sources. Clang C++17 -Wall -Wextra -Werror ASan/UBSan nonrecovering: six standalone environment cases (unset, extend, original, trace, invalid, empty) and eight synthetic CMake/Ninja hook runs (six enabled/default and two explicitly compiled-out) passed, including original render call, XY restoration and the existing motion blur off gate. Clean PC-host fixture configuration enabled coverage without an explicit option. New default launch has not yet been verified in actual Windows gameplay; the correction itself was already owner-verified at 16:9. Public Alpha 0.1 unchanged.

## 2026-12-06: graphics settings phase 1 — anisotropic filtering and output resolutions

Owner confirmed that the permanent corrected motion-blur default works in Windows gameplay. Owner reports no currently observed rendering corruption and prefers graphics settings and performance before alternative APIs. Preserve OpenGL as reference; no DX9/11/12 or Vulkan backend is implemented by this change.

The optional startup INI setting anisotropy=original|2|4|8|16 (default original) is exposed in the launcher. PC host renderer generation includes pc_anisotropy.cmake after pc_host.cmake and the existing draw-state cache patch. The pinned WiiKit renderer binds eight reusable GX samplers; query GL_EXT_texture_filter_anisotropic or GL_ARB_texture_filter_anisotropic and the driver maximum on the render thread, then clamp the requested value. Missing support or proc, invalid maximum, or original selection retains 1x and issues no anisotropy parameter writes. Only eligible decoded textures with multiple mip levels, linear magnification and linear mipmapped minification (GX modes 5/6), perspective projection, and no indirect stages in the draw get the requested anisotropy. EFB-derived textures, orthographic draws, missing textures, non-mipmapped and nearest-filtered textures retain original sampling. Track anisotropy per sampler independently of the BP mode cache, resetting to 1x on a later ineligible bind even when GX sampler register values have not changed. No forced mipmap generation, LOD bias, wrap/filter override, GX copy modifications, TEV shader changes or new texture cache. This conservative policy may skip some valid world textures and is not a guarantee of sharper roads; owner A/B screenshots and logs are required. Log UC_AF requested=16 effective=16.0 and first eligible change UC_AF applied=16.0 map=... levels=... (actual values depend on driver and texture).

The launcher now labels output/window resolution separately from internal EFB scale, offers 854x480, 1280x720, 1600x900, 1920x1080, 2560x1440 and 3840x2160; F1 Display > Window size exposes the same choices. These change windowed output size, not actual internal framebuffer resolution or exclusive display mode. Existing fullscreen remains desktop borderless. Internal resolution remains 640x528 times scale 1–4 (or auto); 4K output does not imply internal 4K.

Validation: exact committed helper, standalone test and hook blobs 6764d49fb29a50984293da246a72e700f25a3aab / ae6c7fd571e293040f89d93a7ffe9eca0d27657e / b6d14c2314ed7180cc948091e92ae565e0070b5b matched local sources. Clang C++17 -Wall -Wextra -Werror ASan/UBSan tests passed for valid/invalid config tokens, driver limit/NaN/infinite fallback, all min/mag modes, orthographic/indirect exclusions, per-unit redundant writes and reset. Actual CMake hook compiled and executed against an original-free synthetic sampler/GL fixture; transitions with identical BP state between decoded/EFB/orthographic/indirect textures, missing extension/proc and original mode passed. Deliberately changed anchor rejected configuration. Six transformation anchors verified unique in pinned upstream video.cpp after PC-host include insertion; full transformed upstream renderer has not been compiled here (pinned source accessible via connector, no local complete runtime checkout). Windows PowerShell unavailable: updated actual launcher Save-Config regression test covers old INI insertion and repeated save with anisotropy but has not been run. Real driver, visual fidelity, FPS, native Windows link and F1 dialog validation pending. Public Alpha 0.1 unchanged.

Reproduce source tests in this directory:
```sh
clang++ -std=c++17 -Wall -Wextra -Werror test_pc_anisotropy.cpp -o /tmp/uc-af-test
/tmp/uc-af-test
cmake -DTEST_DIR=/tmp/uc-af-hook -DCXX=clang++ -P test_pc_anisotropy_hook.cmake
```

Owner A/B: rebuild integrated PC host, choose original then 16 in launcher, keep same scale/output/LOD/distance/VSync settings, compare the same road, HUD, motion blur, menus and FPS; send UC_AF lines. If requested>1 but effective=1, inspect extension availability. If effective>1 but no applied line, inspect eligible draw usage before relaxing guards. Next: verify this setting, add optional AA in final presentation (not guest EFB), then consolidate quality presets and fresh frame-time audit.

## 2026-12-06: owner-verified 16x anisotropic filtering

Owner tested the graphics-settings revision bd4c249 in native Windows free roam, on RTX 4060 Laptop GPU, OpenGL 4.5 NVIDIA 621.24, EFB scale 3 (1920x1584), swap interval 1. Log reports UC_AF requested=16 effective=16.0 and UC_AF applied=16.0 map=0 levels=3. Owner screenshot and feedback indicate improved perceived texture sharpness. Scenery and traffic factors remain 2.00; corrected blur default still applies. Mark anisotropic filtering owner-verified in this configuration. No synchronized original-vs-16x comparison or performance measurement was supplied; exact affected world materials and frame-time overhead remain unquantified. Other filtering levels and resolution menu choices are not individually owner-verified. Keep original default for compatibility pending preset consolidation; no runtime source or public Alpha 0.1 changes in this documentation commit.

## 2026-12-06: optional final-display FXAA-style anti-aliasing

The owner approved proceeding after 16x AF gameplay verification. New startup setting antialiasing=off|fxaa, default off and restart required, is available in the launcher. The independently written lightweight directional edge filter uses a luminance contrast threshold and up to nine bilinear samples. It is an FXAA-style approximation, not the official NVIDIA reference implementation. The shader reads the already completed XFB, uses the existing picture rectangle and top-row-first orientation, and writes directly into the default framebuffer in place of the existing presentation blit. A dedicated linear/clamp sampler does not touch the GX samplers, anisotropy settings or guest texture contents. It does not allocate or modify EFB/XFB resources, TEV shaders, game logic or pacing. The original black clear and screenshot path remain. Existing draw-state cache invalidation runs at the start of presentation; the AA pass restores the original VAO and unbinds its sampler, and the next GX draw re-establishes the remaining draw state. If shader link, uniform lookup or sampler creation fails, use the existing blit. Off creates no new shader or sampler and follows the original presentation path. Because HUD and world are already composited, the filter can soften HUD/text and cannot remove every temporal or geometry alias; no MSAA or SMAA is included.

Validation: exact committed helper, hook and parser test blobs e103c6337c5a69cf70ce94f96e1460d4272d6568 / 2e5afef5eb2bdf88ff097ae93215436d4c4de714 / 6a63e3e96f9485a373669aa5dadb98c3452db8cd matched local tested sources. Clang C++17 -Wall -Wextra -Werror ASan/UBSan nonrecovering parser test passed. Actual CMake hook generated and compiled the original-free mock fixture under the same compiler/sanitizer flags: Off, link failure, missing uniform, failed sampler allocation, enabled path, draw parameters, VAO and sampler restoration passed. Four patch anchors matched uniquely in pinned WiiKit video.cpp after PC-host include insertion. Actual GLSL compiled/linked and rendered synthetic textures through a local surfaceless EGL OpenGL 4.5 core Mesa 25.0.7-2 context; flat RGB preserved exactly, horizontal red/blue boundary unchanged and correct orientation, letterbox black untouched, 2:1 diagonal edge produced intermediate values with 188 of 4096 pixels changed. No GL error in those cases. This is a shader test, not an actual WiiKit game render or hardware benchmark. Full transformed renderer compilation and owner Windows gameplay remain pending. The launcher regression script was extended but PowerShell is unavailable locally. No public Alpha 0.1 changes.

Reproduce parser and mock integration tests in this directory:
```sh
clang++ -std=c++17 -Wall -Wextra -Werror test_pc_fxaa.cpp -o /tmp/uc-fxaa-test
/tmp/uc-fxaa-test
cmake -DTEST_DIR=/tmp/uc-fxaa-hook -DCXX=clang++ -P test_pc_fxaa_hook.cmake
```
Owner A/B: keep the current 3x scale, 16x AF, output resolution, vehicle and distance settings identical, choose off then fxaa with a restart. Confirm UC_FXAA requested=1 effective=1 and UC_FXAA applied source=... output=...; compare vehicle outlines, fences, signs and HUD, motion blur, menu appearance and FPS. If too soft, retain off or tune the filter only after comparison. Next consolidate quality presets and measure performance with matched settings.

## 2026-12-06: Windows FXAA activation and gameplay validation

Owner supplied a native Windows gameplay screenshot and runtime log after testing revision 20fb0ca. RTX 4060 Laptop GPU, OpenGL 4.5, swap interval 1, EFB scale 3 (1920x1584). UC_FXAA requested=1 effective=1 and UC_FXAA applied source=1920x1440 output=1920x1080 confirm successful initialization and presentation. UC_AF requested=16 effective=16.0 and first eligible application also logged. Scenery and traffic factors remain 2.00; corrected blur coverage still applies. Screenshot shows free roam with the rear-view mirror and HUD visible, no obvious presentation corruption. This establishes native activation and visible gameplay, not a controlled AA quality comparison or measured performance cost. Keep AA optional/off by default; no new renderer code or release artifact changed. Next consolidate graphics presets and profile frame throughput.

## 2026-12-06: trilinear texture filtering and Windows executable branding

The next optional graphics setting is texture_filtering=original|trilinear, default original, restart required. For ordinary decoded textures only, use the same eligibility guard as AF (more than one mip level, perspective projection, linear magnification, no indirect stages). Upgrade GX minification mode 5 (linear texel filtering, nearest mip selection) to GL_LINEAR_MIPMAP_LINEAR; already trilinear mode 6 is unchanged. Never invent mip levels or alter LOD bias, LOD limits, texture contents, EFB copies, HUD sampling or nearest filtering. The per-sampler override is tracked independently of the BP mode cache. If texture eligibility changes while GX registers are unchanged, update only the minification parameter; otherwise the existing sampler setup sets the effective min filter. AF remains independently configurable. Logs: UC_TF mode=trilinear and first actual upgrade UC_TF applied=trilinear map=... levels=... . A missing applied line means no eligible mode-5 draw was seen, not necessarily a failure. Launcher persists the new setting and limits the dialog height to the primary screen work area while preserving scrolling.

Actual local validation: Clang C++17 -Wall -Wextra -Werror with ASan/UBSan nonrecovering passed the standalone exhaustive 2048 eligibility combinations and parser checks, and actual AF+TF CMake-transformed synthetic fixture, including identical-register decoded/single-level/EFB/orthographic/indirect transitions, original setting, existing trilinear mode and independent AF parameter updates. Exact Git blobs matched local tested sources for pc_texture_filtering.h (cd4b5ccb7cd04b1a802a44b5b6115dcd6c3ce1d7), pc_texture_filtering.cmake (04aa0ba3021c8b8e02e32f99ad08b98ce92463a2), test_pc_texture_filtering.cpp (440ed57830be8e6428a2cdb6e9543c49b9657688), test_pc_texture_filtering_hook.cmake (27950460d3d90d8a4adebf0e96e8fe7dbe90f922) and fixture (cfb01d47637a9931c75687dccaf72673d89bbdff). Checked all 16 AF/TF/FXAA rewrite anchors in pinned WiiKit with PC-host include insertion; full renderer compilation not performed. Reproduce with clang++ -std=c++17 -Wall -Wextra -Werror test_pc_texture_filtering.cpp -o /tmp/uc-tf-test and run it, or cmake -DTEST_DIR=/tmp/uc-tf-hook -DCXX=clang++ -P test_pc_texture_filtering_hook.cmake. PowerShell Save-Config regression updated; not run locally.

Owner requested nfs.exe instead of wiiboot.exe, plus an uploaded ICO. Opt-in UC_PC_WINDOWS_BRANDING=ON in the Windows PC-host integrated build changes only the target output name to nfs; the CMake target remains wiiboot. Existing default build/CI contracts and public Alpha 0.1 remain unchanged. UC_PC_ICON is an optional owner-local ICO path; owner supplied a valid one-image 150x150 32-bit ICO. Original artwork is not committed or redistributed. CMake copies it into the private build and embeds resource 101 along with unofficial port VERSIONINFO metadata (no new release version assigned). The SDL window gets WM_SETICON on Windows for big/small icons using a separate Win32 translation unit to avoid macro pollution in the renderer; user32 uses the upstream plain target_link_libraries signature. Launcher reads generated uc_pc_executable.txt (strict nfs.exe or wiiboot.exe allowlist) rather than guessing between old/new binaries, and uses Root/nfsuc.ico for its own form if available. Missing marker retains the old path for legacy builds. The branding option remains off by default until installer/build-script migration; do not rename a public release artifact. Existing old executable is not deleted. Reconfigure with branding OFF to restore the previous output and marker.

Owner setup: place the supplied nfsuc.ico at C:/UC-private/nfsuc.ico and configure the existing integrated build with -DUC_PC_WINDOWS_BRANDING=ON -DUC_PC_ICON=C:/UC-private/nfsuc.ico (existing UC_RENDERER_PERF and UC_PC_HOST ON required). Build --target wiiboot as before; launch via updated PowerShell launcher. Expect build-integrated/nfs.exe, executable metadata/icon, UC_PC_ICON big=1 small=1, and nfs.exe in Task Manager Details. Actual taskbar/window/Explorer behavior requires owner Windows verification. A Windows resource compiler is required for branding; if configuration cannot find RC, report the exact error. With no icon specified branding still supplies version metadata.

Local CMake/Ninja configuration fixtures with a mocked RC compiler verified output marker wiiboot.exe when off, nfs.exe when on with/without ICO, byte-exact private ICO copy, generated RC resource line, invalid icon header rejection, and correct placement of the window icon call. Checked two unique icon anchors in pinned source after AF/TF/FXAA transformations. This is configuration-level testing only: no real RC compilation, PE link, Win32 icon call or full Windows build tested. No installer changes, no runtime performance claim. Next: owner validate trilinear and executable branding, then graphics presets and fresh performance audit.

## 2026-12-06: Windows trilinear and icon validation

Owner supplied free-roam screenshots and a native Windows log following revision 00f5237. On RTX 4060 Laptop GPU with OpenGL 4.5, EFB scale 3 and swap interval 1, UC_PC_ICON big=1 small=1 confirms successful Win32 icon loading and assignment calls. UC_TF mode=trilinear and UC_TF applied=trilinear map=0 levels=5 confirm an eligible sampler upgrade; 16x AF and FXAA also initialize and apply. Scenery and traffic remain at 2x. Screenshots show normal visible free-roam rendering. Actual executable filename in Task Manager and Explorer icon appearance are not independently shown by this evidence; no measured filtering overhead or controlled image comparison. Retain optional branding and filtering defaults until preset/release integration. No runtime or public release changes in this documentation commit. Future modding direction discussed with owner: preserve original internal resource archives by default, investigate optional loose-file overrides with fallback to original loading; not yet implemented or profiled. Next priority graphics presets and performance measurement.

## 2026-12-06: unified graphics presets and presentation throughput instrumentation

Owner approved Original, Performance and High Quality profiles after the successful trilinear/icon test. The launcher exposes an explicit Graphics preset shortcut and Custom. Each preset applies only eight existing controls: scale (1/2/3), AF (original/4/16), texture filtering (original/trilinear/trilinear), AA (off/off/fxaa), vehicle detail (default/default/high), scenery distance (1/1/2), traffic distance (1/1/2), motion blur (on/on/on). The original preset denotes original-quality sampling/LOD, not a byte-identical stock console mode: PC widescreen and corrected blur fixes remain. The saved individual controls remain canonical; no new runtime INI preset key. Initial display derives the matching preset without applying it, a user selection explicitly applies values, manual edits recompute the match, Custom applies nothing. Output resolution, fullscreen, VSync, aspect, queue depth, HUD, keyboard profile, livery, and speedbreaker tint are not changed. Save/Play use the existing validated atomic INI writer. Verified all 24 preset values against the actual launcher choices; added AST-extracted PowerShell preset/persistence tests, including no mutation of unrelated controls and invalid choice rejection. PowerShell unavailable in the local environment, so actual script/WinForms execution remains unverified.

New optional -PerformanceLog launcher switch sets WIIKIT_PERF=1 for the child process, preserving existing normal launches and environment-driven research behavior. Within the pinned renderer generation pipeline, pc_present_perf.cmake adds render-thread-only instrumentation. Each XFB copy gets the existing monotonic copy counter as its generation when profiling is active. The actual chosen XFB in present() supplies its generation. SDL3 swap success is checked (https://wiki.libsdl.org/SDL3/SDL_GL_SwapWindow). Once per existing reporting interval, UC_PRESENT_PERF reports interval_ms, xfb_copies, successful swaps, changed XFB generations relative to the preceding successful swap, repeats, empty, and failed. Changed is a proxy for fresh output, not proof of distinct pixel content or frames physically displayed by the compositor/monitor; switching back to an older generation also counts as changed. Empty resets prior generation; failed swaps do not advance it. The original FPS title is unchanged. No GPU queries, extra synchronization, changes to VI pacing, or new draw operations. Existing renderer/texture/vertex/wait/readback timing remains available and overlaps across threads, so do not sum it as frame time.

Validation: exact helper and test blobs 71a80fd22405d4af1ce405b892532e460e9523d1 and 255c0ee7f8c36be29060f9e7a915e0a66aa59721 passed Clang C++17 -Wall -Wextra -Werror ASan/UBSan nonrecovering. Actual CMake hook compiled and executed original-free mock fixture with same compiler/sanitizer flags; changed/repeated/empty/failed swaps, interval reset, old-generation transition and profiling-off behavior passed. Exact hook/fixture blobs 1fab3624a3a8f56b276849e8487a247d2d386084 / 692a86c5224a06cb1462f447d07811e527bd2cc7 / 8c301d4d4995b86478b62f266ff33ed949e84bed verified. Seven unique anchors verified against pinned video.cpp with the existing shader-key include added; inspected other renderer patches for conflicts. Full Windows compilation and actual gameplay measurements pending. No performance gain claimed; no public Alpha 0.1 changes.

Owner benchmark: launch with -PerformanceLog, warm up in free roam, keep route/output resolution, VSync, controls, traffic and graphics options fixed. First test High Quality at scale 3, then change only scale to 2, then 1; VSync off for throughput diagnosis. Collect about 60 seconds of steady driving logs per run, excluding loading and menus. Restore normal preferences afterward. The existing perf lines and UC_RENDER_PERF identify CPU/GPU-side bottlenecks, UC_PRESENT_PERF distinguishes copy throughput from changed presentations. Target 60 changed presentations/s (16.67 ms) where original game pacing permits, but actual monitor presentation needs independent verification.

## 2026-12-06: reference SMAA 1x host presentation option

Added antialiasing=smaa alongside off and fxaa. Off remains default; existing High Quality preset remains FXAA and SMAA is an explicit Custom choice. The INI parser makes the two modes mutually exclusive and the Windows launcher accepts and persists the new token. Restart required. The PowerShell regression test now covers SMAA persistence and Custom classification; PowerShell was unavailable in the local test environment. No live F1 AA switching.

Vendored MIT-licensed iryoku/smaa reference from 71c806a838bdd7d517df19192a20f0c61b3ca29d in third_party/smaa with copyright/license intact, both complete original area (160x560 RG8, 179200 bytes) and search (64x16 R8, 1024 bytes) tables. Both LUT and license Git blobs match upstream. Connector-decoded SMAA.hlsl text matches exactly; the vendor blob SHA differs from upstream (0c9269182dc1c3fa585718fb793ef871e390673b vs 2c8d4979edb78d7ca9a8c251e01ae6518f48789f), so no claim of byte-identical shader file. CMake embeds reference text in adjacent raw strings at configure time. No runtime external files or download. No proprietary game code/assets committed.

SMAA_GLSL_4 + SMAA_PRESET_HIGH, standard 1x zero subsample indices, luma edge detection, blending-weight calculation (official lookup textures and diagonal/corner logic), neighborhood blending. Resolve XFB into output-picture-sized RGBA8 first using original linear blit mapping without vertical flip; intermediates are top-row-first; final neighborhood pass flips Y in the original destination rect. All intermediate sampling is linear/clamp, non-sRGB; neighborhood blending in gamma space as allowed by upstream. Three reusable RGBA8 output-sized targets, one private FBO, one sampler and two small LUTs; allocate/recreate on picture resize. Approx 24.9 MB of target storage at 1920x1080 and 99.5 MB at 3840x2160, plus driver overhead. No temporal jitter, motion vectors or MSAA, no stencil masking yet, no repeated-XFB reuse. Only final presentation changes; original GX and EFB readback logic and VI cadence are untouched. Existing GL draw cache invalidates at present entry, sampler/texture bindings 0..2 are cleared, VAO and default framebuffer restored; original blit used if requested SMAA fails shader/resource init, allocation or draw. Logs UC_SMAA requested/effective and first applied source/output dimensions; effective at startup means shader/resource init, actual applied log confirms rendering. Existing FXAA path remains unchanged for its own setting.

Local validation:
- Exact pc_smaa_shader.h (eed2680a03566236276c859b99baddb0be341d1f), pc_smaa_renderer.h (78156882fe39af06f9a5e610ce2b39b5d7ba82de) and test_pc_smaa_renderer.cpp (515254c54eb168d1e1f3a6d6bc61ce5605179dad) tested with Clang C++17 -Wall -Wextra -Werror ASan/UBSan nonrecovering. Four modes normal, link, fbo, draw passed. Checked off, pass count, no framebuffer feedback, sampler/VAO/default framebuffer restore, reuse on same-size, reallocation on resize, invalid-size guard and disabling after failures.
- Four unique SMAA patch anchors verified after FXAA transformations on pinned WiiKit video.cpp; GL entry points checked against pinned gl.h. Local CMake fixture exercised actual hook and compiled embedded multi-chunk source, compared reconstructed text exactly to its input.
- Actual Mesa 25.0.7-2 EGL OpenGL 4.5 core: C++ wrapper assembled and linked all three reference shaders; connector-derived reference text stripped comments/outer whitespace (22,799 characters, FNV1a32 ec7beb18), exact first 80 rows of official 1x area table (FNV1a32 42e82928; remaining rows zero-padded in local fixture), complete search table (0100c405). Synthetic 64x64 image, offset 8x8 window margins: flat and straight horizontal edge exact, orientation/letterbox correct, diagonal 64 pixels changed with intermediate edge intensities; no GL errors. Local data transfer limitation: full upstream source and full area table were not available as raw local files, so do not claim a full-table GPU run. Committed standalone test_pc_smaa_gl.py (d3ca1e2113b40fc2dd6842c2ebe01445ee9b9a06) uses the complete vendored files when run from a real checkout; exact script tested locally with the above fixture. Full Windows native build, NVIDIA shader compile, actual game visual comparison, performance and PowerShell regression remain pending.

Reproduce in research/wiicompiled_undercover:
```sh
clang++ -std=c++17 -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all test_pc_smaa_renderer.cpp -o /tmp/uc-smaa-test
for mode in normal link fbo draw; do /tmp/uc-smaa-test "$mode"; done
python test_pc_smaa_gl.py
```
Owner: rebuild existing integrated target, select smaa under anti-aliasing (restart). Keep 3x EFB, 1080p output, one queued frame, VSync off for comparison. Keep UC_EFB_GATHER=1 and UC_EFB_COMPACT=1 as in latest verification-off run, both verify flags unset. Inspect UC_SMAA requested=1 effective=1 and applied source=1920x1440 output=1920x1080 preset=high; compare car silhouettes, fences, road edges, HUD and ~60 s ordinary gameplay against FXAA. No measured game performance benefit or superiority claim. Public Alpha unchanged. Synchronization and VI pacing optimization remain separate next targets.

## 2026-12-06: owner Windows SMAA gameplay smoke test

Owner supplied a free-roam screenshot and console log for revision 6545eb6. NVIDIA RTX 4060 Laptop GPU, OpenGL 4.5 NVIDIA 621.24, 3x EFB (1920x1584), queue 1, VSync off, 16x AF, trilinear, 2x scenery/traffic, corrected blur. UC_FXAA requested=0 effective=0, UC_SMAA requested=1 effective=1 and UC_SMAA applied source=1920x1440 output=1920x1080 preset=high confirm the SMAA startup and actual presentation path. No SMAA fallback/error reported. Owner describes the image as sharper; screenshot shows intact HUD, orientation, car and road rendering with no obvious new corruption. Not a same-frame A/B image-quality comparison, nor a comprehensive resize or all-mode test.

Gameplay section after traffic initialization contains 14 complete reporting intervals (14.007118 s): 722 XFB copies, 837 swaps, 701 changed generations, 136 repeats, zero failed/empty swaps, zero missing/fallback selections. Rates 51.545 copies/s, 50.046 changed/s, 59.755 swaps/s; repeats 16.25%. All 722 copies have matching EFB requests; mean producer wait 2.348417 ms, gather 2.266018 ms, conversion 0.004542 ms. Last complete compact report 720 captures, zero expansions, verify off. Excluding first five gameplay intervals leaves only 9.003377 s / 466 copies, 51.758 copies/s. Earlier FXAA benchmark had 79 selected intervals with mixed readback frequency; this short sample cannot isolate SMAA cost from scene/driver/workload differences. Do not interpret frontend/movie high XFB-copy counts as displayed gameplay FPS. No GPU timer query for SMAA yet. Windows visual smoke test passed; controlled performance, resize and launcher regression testing still pending. Keep both AA options and existing presets unchanged. No runtime edits or public Alpha changes.

## 2026-12-06: host brightness control and launcher input settings

Added brightness=70..150 (integer; launcher 10-point steps), 100 neutral/default. This is a midtone gamma adjustment, not physical monitor backlight or exposure: RGB output c becomes pow(clamp(c,0,1),100/brightness), with exact neutral bypass at 100 and unchanged alpha. Black and white endpoints preserved. Applies after FXAA or final SMAA neighborhood blend; with AA off and nonneutral brightness, reuse FXAA shader's explicit bypass branch to sample the XFB with no edge filter. AA off + brightness 100 keeps original blit, no extra pass. No changes to guest EFB, depth, lighting, texture sampling, motion blur, save data or timing. Settings startup-only; restart to apply. Existing presets don't modify brightness. Logs UC_BRIGHTNESS percent=N (requested at setup); AA-off nonneutral draw logs UC_BRIGHTNESS applied percent=N. If shader init fails the original blit fallback remains. No live F1 slider yet. Controller selector and custom keyboard editor documented in WIIKIT_PC_INPUT.md. Public Alpha unchanged.

Validation: exact committed pc_settings.h blob 4228032d045d7eb776320452df91bf05e1abf169, test_pc_brightness_settings.cpp 36ee8ed876177aaf920bdd16cad12bdf7c16f59e passed C++17 -Wall -Wextra -Werror ASan/UBSan, all 81 integer levels with all 3 AA modes, legacy WASD, custom and pc pad settings and invalid/duplicate rejection. Exact FXAA shader aa9dc146f3dafe81c71794470732ac8a42edd111, SMAA shader f58853325a7da4af366ae599384b11e4be43061c and renderer b6cb97d948cd49457cbfe4dac34abf69b614c91b verified locally. Actual Mesa EGL OpenGL 4.5 tests passed original flat/straight/diagonal/letterbox cases and 70/100/150 brightness values (FXAA, no-AA bypass, SMAA; midtones within one 8-bit channel value of expected, black/white endpoints exact). SMAA fixture uses same comment-stripped reference and original 1x LUT subtexture as previous local test, not a complete Windows runtime. Updated actual FXAA CMake hook fixture (9c405c7e45970cae94bfb5dc54138237549fbc72 / c9c5f1cbf43d46de3d570eaebb139f7aa74992ea) and SMAA synthetic renderer test f83b00554e767b4e5e0eb500d4898e8b6213a409 passed ASan/UBSan including fallback and uniform setup. Eight FXAA/SMAA patch anchors verified on pinned source. Updated SMAA GL diagnostic with brightness checks. Windows build, visual test, PowerShell launcher tests and pad gameplay pending. No new performance measurements or claims.

## 2026-12-06: Windows brightness frontend smoke test

Owner supplied main-menu screenshots labelled 150% and 80% and a console log for the 80% run. Log confirms UC_BRIGHTNESS percent=80, UC_FXAA requested=0 effective=0, UC_SMAA requested=1 effective=1 and UC_SMAA applied source=1920x1440 output=1920x1080 preset=high, plus applied AF16 and trilinear on RTX 4060 Laptop GPU, NVIDIA OpenGL 4.5, 3x EFB. Visible scene is materially brighter at 150% than at 80%, with UI, vehicle and original scene intact; different song notifications and no identical-frame comparison, so do not claim a pixel-exact gamma test. The supplied log independently confirms 80% configuration only. No new apparent rendering corruption in these screenshots. Mark brightness Windows frontend smoke-tested with SMAA; 100% reference equivalence in the actual game, gameplay, AA-off/FXAA Windows checks, settings persistence and broader hardware testing are still pending. No new runtime changes or public Alpha changes.
