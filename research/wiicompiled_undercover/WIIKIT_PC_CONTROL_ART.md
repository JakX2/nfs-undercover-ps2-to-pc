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

## V2 owner validation and prompt inventory (December 4, 2026)

Owner screenshot confirms the V2 keyboard panel and Backspace icon
both appear on the original Controls page on Windows. The title bar
reports 60.0 FPS at that moment, not a sustained performance test.
Original callout labels and lines still overlap some keycaps; redundant
pedal labels and the unused shoulder remain. The artwork is still a
prototype, not a completed keyboard-native frontend.

The owner supplied a private RAR with 12 PNG entries and five directory
entries. The PNGs were decoded; 10 unique base-level RGBA images remain
after deduplicating the three identical Classic B captures. FNV-1a
fingerprints (same byte order as the current override):

| Visual | Dimensions | Fingerprint | Example capture / ID |
|---|---|---|---|
| Classic A | 32x32 | f07eda6cb91acfd4 | 5 / 5F |
| Classic B | 32x32 | e19f0b7db7912c4d | 4, 5, 7 / 6E |
| Classic X | 32x32 | bf33733a4c917a1f | 4 / 1AB |
| Classic Y | 32x32 | 71a2059fff64f27a | 5 / 1C8 |
| Plus icon | 32x32 | eea435121c970854 | 6 / 11 |
| Unlabelled circular mask | 32x32 | 44a41c8aeb2d1363 | 4 / 178 |
| Horizontal Wii Remote | 512x128 | e3a992aa8aa069dd | 6 / 12 |
| Remote and Nunchuk | 256x256 | 8e23edf9316ca3cf | 7 / 80 |
| Classic controller | 256x256 | bc1b2ac103088bca | 7 / 81 |
| Nintendo logo | 128x64 | 35ab764b71181ebe | 1 / 26 |

Capture IDs are diagnostic only. Fingerprint matches do not establish
the action or menu context. Classic A can be Accept or Accelerate,
Classic B Back or Brake, and X/Y racing actions can differ in other
screens. Avoid blanket replacements for context-dependent icons;
identify FNG objects/action semantics or use appropriate input-context
routing. Preserve the Nintendo logo and unclassified mask unless
there is a specific verified reason to alter them. No original images
or proprietary archives were added to Git.

## Native text override experiment

Private analysis of the verified RX9E69 ELF and decompressed
FeControllerConfig_Rev.fng identified separate text objects for Classic
A (ef3ef121) and B (ef3ef122). SetupPlatSpecificLabels assigns their
pedal localization hashes d8af6485 and c1c92f0f respectively; the actual
pedal shoulder objects have different hashes. Runtime FEObject fields
+16 (object hash), +24 (type) and FEString +100 (localization hash) were
checked against the original functions. FeControllerConfig::mInstance
is at 8070ba9c and its constructor establishes it.

Opt-in UC_PC_CONTROL_TEXT=ON patches only the verified original
RenderString callsite 801b3cc0 (return PC 801b3cc4) after GetStringToRender.
Original RenderString supplies r28 as the FEString and SP+216 as a
1024-wide-character buffer. The helper substitutes Accept or Back in
this temporary buffer only after checking the active instance, object
type, both hashes, address bounds and alignment. No localization
archive, FE object data, binding, or game executable is modified.
The original glyph and cache construction path is retained.

Enable at launch with UC_PC_CONTROL_TEXT=1, UC_CLASSIC_CONTROLLER=1
and the existing UC_PC_CONTROL_ART path. This is an explicit keyboard
prototype; the new literal labels are English regardless of the selected
game language, and the override is not yet input-device-aware. The
art path must point to a valid local keyboard panel. Unsetting
UC_PC_CONTROL_TEXT and restarting restores original labels. The unused
label and all original callout geometry remain unchanged.

Validation: standalone helper test compiled and ran with Clang C++17
-O2 -Wall -Wextra -Werror and ASan/UBSan at -O1; both positive
mappings, mismatched hashes/type, inactive screen, alignment and
RAM boundary cases passed. The CMake transformation configured and
compiled a synthetic translated shard, and rejected an altered
callsite. The three committed source blobs match the locally tested
files. The expected translation anchor was derived from the pinned
WiiKit emitter and original verified ELF. The full actual translated
shard and Windows gameplay are not yet tested. No proprietary
translated sources or assets were published.

## V3 rectangular panel and title-screen presentation

Owner screenshot on December 4 verifies the two scoped Accept/Back
labels, existing keyboard artwork and Backspace prompt in Windows.
V3 independently drawn rectangular keyboard panel is an owner-local
349524-byte RGBA8 mip chain; no renderer change is needed for it.
The existing 5460-byte Backspace art is unchanged. Original line
geometry and the unused shoulder callout remain.

New optional UC_PC_FRONTEND=1 launch mode (requires
UC_CLASSIC_CONTROLLER=1) extends UC_PC_CONTROL_TEXT=ON. The temporary
rendered wide string is matched against the complete English prompt,
and for the title prompt also against localization hash 5dd496d8,
verified in ENGLISH_GLOBAL.BIN. It substitutes "Press Enter to Continue".
A separate complete-string match for the owner screenshot's loading
warning substitutes "Loading. Please do not reset or switch off your
computer." The loading string was not located verbatim in the inspected
English language archive; its actual render path is unverified.
No saving or loading state is altered.

UC_PC_TITLE_CLEANUP=ON adds a separate owner-local translated shard
patch to the original SplashScreen constructor (80463518), immediately
after the SetVisibility call at 80463740. DEMO_SPLASH.fng in FRONTB2.BUN
contains group dac02886 with the two licensing labels and Nintendo
image; the copyright text belongs to a different group. With the
explicit frontend launch mode enabled, the patch finds that group
using the original FE API, checks its hash/type and RAM bounds, then
calls the original SetVisibility(false). Guest register context is
restored after the added calls. No global logo texture override,
original archive edit, or removal of the EA copyright. Later screen
scripts could change visibility again; verify on Windows.

Validation: existing controls helper and new frontend helper passed
Clang C++17 -O2 -Wall -Wextra -Werror, new helper also passed ASan/UBSan.
Synthetic translated shards configured and compiled together with both
CMake options enabled; a stubbed title test verified original call,
optional hide, register restoration, null result, wrong group type and
wrong hash. Three committed implementation blob hashes match the
locally tested files. Actual translated Windows compilation and the
new title, loading and V3 artwork appearance are pending. The
controller-introduction/autosave notice redesign is not implemented.
The overrides are explicitly opted in, not active-device-aware;
English replacements do not provide localized PC prompts. Unset
UC_PC_FRONTEND and restart to restore the original splash/text.

## Title owner validation and autosave notice prototype

Owner screenshot verifies the PC title prompt and licensing-group hide
with EA copyright and background preserved. Loading warning replacement
and V3 keyboard appearance have not been independently confirmed.

The controller introduction is in Loading.fng, JDLZ at GLOBALB.BUN
0x4afe0c. Both language hashes (6beb01e7 and ef9bea80) were verified
in ENGLISH_GLOBAL.BIN and the decompressed FNG. Its resource list
includes Wii_mote_horizontal.tga; capture 6 provided its 512x128
decoded image, FNV-1a e3a992aa8aa069dd, visible alpha bbox 0,0,297,81.
New original autosave artwork fits that atlas region and has a full
10-level 349532-byte RGBA8 mip chain. The save symbol is illustrative,
not the verified in-game autosave indicator.

Build with existing UC_PC_CONTROL_TEXT=ON and UC_PC_CONTROL_OVERRIDE=ON.
Launch with UC_PC_FRONTEND=1, UC_CLASSIC_CONTROLLER=1,
UC_PC_AUTOSAVE_NOTICE=1, UC_PC_AUTOSAVE_ART pointing to the new local
file. The existing text helper maps those two specific language hashes
to English PC autosave instructions. The artwork override matches
the exact original decoded texture; it may affect shared uses.
Text and art activation are opt-in, not device-aware. The art path
must be valid: the text gate checks its presence in the environment,
not file contents. Original Tab/Plus dismissal, original Plus icon,
loading and actual save logic remain unchanged. No Enter remap for
this screen yet. Unset both autosave variables to restore presentation.

Validation: exact ELF and language entry verification, decompressed
FNG inspection, capture fingerprint recomputation, asset mip size and
ZIP integrity checks. New helper test passed enabled, disabled and
missing-art-variable cases using Clang C++17 -O2 and enabled ASan/UBSan;
previous two text helper tests passed with the updated header. Local
header blob matches committed source. Texture changes source-checked,
not compiled against the complete renderer. Full Windows compilation,
screen appearance, line wrapping and Tab dismissal need owner testing.
No original archives, textures or translated code committed.

## Autosave cleanup, revision 2

Owner screenshot verifies both autosave text replacements; the Wii
Remote artwork was still visible and the Plus prompt unchanged. The
owner requested removing both graphics and changing Accept to Enter.

The original Loading.fng contains image object 473b65e5 (resource
Wii_mote_horizontal.tga) and image 072ae3c9 (Start.tga). The label
objects fedb0137 and 0a6d8aa9 reference localization hash 159d2f37
(Accept). Both PAD_ACCEPT (406415e3) and PAD_START (b5af2461) are
routed to the same script message 82000b61 in the package. Thus no
global input mapping or artificial button event is needed; Enter
already maps to Classic A, while Tab remains the fallback. Actual
Enter dismissal of this screen still requires owner verification.

With UC_PC_CONTROL_TEXT=ON and the existing explicit frontend,
Classic and autosave notice launch flags, the new patch checks the
active package via a bounded read-only traversal matching the
original FindPackageWithControl implementation (801ab214). It
requires the exact Loading.fng name and the identified object hashes
and types; the original Accept string must also match for the label.
The two reminder body labels are similarly scoped. RenderObject
(801b3f04) skips the two image draws before its cached-render path.
No visibility flags, save/loading logic, state machine or keyboard
bindings are modified. The old optional autosave texture file is
no longer required; omit UC_PC_AUTOSAVE_ART to avoid replacing the
shared texture in other screens. Other menus may still use Wii icons.

Validation: exact ELF and FNG fields and message rules inspected;
the updated helper and both previous text tests compiled with Clang
C++17 -O2 -Wall -Wextra -Werror and passed. New helper tested with
notice enabled and disabled, and passed ASan/UBSan. Covers package
name and traversal, malformed pointers, cyclic list, label and
image object hashes/types, and scope. Both CMake transformations
configured and built synthetic shards with the text and object
renderer in the same or separate translation units. Committed
implementation and test blobs match these locally tested files.
Actual Windows build, package guard, final appearance and Enter
behavior remain pending. No proprietary assets or game code added.

## Autosave cleanup, revision 3

Owner screenshot confirms the revised notice, both body labels and
suppression of the Remote and Plus graphics on Windows. At the owner's
request the original localized Accept label is now retained instead of
Enter. Only the two notice body labels are candidates for the autosave
text override. Input bindings and image suppression are unchanged.
The regression test expectations were updated; this small revision has
not been compiled or run on Windows. Enter dismissal was not explicitly
confirmed by the screenshot.

## Five-button keyboard artwork pack

UC_PC_CONTROL_OVERRIDE=ON now additionally accepts UC_PC_PROMPT_ART
in Classic Controller mode. The local binary pack is exactly 27300
bytes: five consecutive full 32x32 RGBA8 mip chains (5460 bytes each)
in A, B, X, Y, Plus order. The independently drawn keycaps read ENT,
BSP, X, SPC and ESC, reflecting the shipped keyboard profile. Alt
and Tab remain alternate keys for X and Plus respectively. All five
source fingerprints were recomputed from the earlier private ZIP
captures; their sizes and CRC32 values matched the corresponding
entries of the owner RAR (RAR decompression backend unavailable).
The selector uses dimensions and FNV-1a, not transient texture IDs.
Unmatched images, including the unclassified circular mask and
Nintendo logo, are untouched. The pack supersedes the older standalone
Backspace image only for matching B content; without the pack, existing
artwork behavior is retained. The F8 live diagnostic is supported.
Omit UC_PC_PROMPT_ART and restart to restore earlier behavior.

This is an explicit keyboard-presentation experiment, NOT per-package
or active-device-aware. It replaces shared button textures wherever
their exact contents occur. For the shipped profile the keycaps denote
physical keys, not action names. Custom bindings and gamepad play can
make the displayed keys misleading; disable the pack in those cases.
In particular, Plus may also accept a screen; Tab is an alternate.
No changes to input mappings or original game archives. The prior
autosave cleanup remains independent.

Validation: generated pack size and ZIP integrity checked locally;
selector C++17 warning-clean build and ASan/UBSan tests passed for all
five offsets, unknown hash, wrong dimensions, null data, short/long
pack, and FNV test vector. Committed header and test blob identities
match the locally tested sources. Renderer integration source-checked;
actual Windows compilation, visual clarity, performance and shared
menu contexts need owner testing. No captured proprietary images were
committed.

## V4 keyboard panel and unused callout
Owner screenshot confirms the V3 rectangular panel and BSP icon in the
controls screen (59.9 FPS counter). Other four icons have not yet been
individually verified visually. V4 removes the unbound ZL keycap; same
349524-byte mip-chain format. The existing RenderObject hook suppresses
the CLASSIC_ZL label (GUID 176e9a) and the fifteen exact image GUIDs in
the five duplicate variants of its three-piece line. The line group
was identified geometrically in FeControllerConfig_Rev.fng at local
position (-57,-85.06), matching the ZL label at (-99,-117). The
FEFindByGUID callback confirms GUID field +12; require matching type,
hash and active package name, and the existing keyboard art/text opt-in.
No input, asset archive or visibility state changes. Helper tests passed
Clang ASan/UBSan for all 16 targets, wrong hashes, an adjacent line,
bounds and package scoping; prior control, frontend and autosave text
tests passed. V4 mip length and ZIP integrity verified. Full Windows
build and actual callout suppression pending; retain V3 as fallback.

## F1 graphics and launcher prototype
With UC_PC_HOST=ON, F1 opens a host SDL modal settings dialog while the
game runs; it is not a custom-rendered in-game overlay. Live window
size presets (1280x720, 1600x900, 1920x1080), fullscreen and swap
interval are supported; current internal scale is displayed read-only.
Window-size selection exits fullscreen. Changes are session-only.
The modal blocks the renderer, similar to the existing F10 dialog;
this is not a verified guest pause. F10 and F11 remain unchanged.
The graphics header passed a mock SDL API compile and ASan/UBSan
test for fullscreen, size, adaptive VSync, cancellation and swap
failure. Actual SDL/Windows compilation and behavior are pending.

The initial Windows PowerShell WinForms launcher is
undercover_launcher.ps1. Run from CLANG64 with
powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File
and the script's full Windows path. It reads the existing PC INI,
edits six known settings while preserving unrelated lines, backs up
the previous file as undercover_pc.ini.launcher.bak, and launches
the standard private build with the previously used optimizations
and optional local art. Defaults target C:\UC-private; -Root and
-RuntimeBin can be supplied. The launcher is an explicit keyboard
prototype; not tested with Windows PowerShell or WinForms here.
F1 settings are not persisted by the dialog. Internal resolution,
console aspect and queue size are launcher/startup settings. Proper
widescreen projection/HUD correction, draw distance and effect
toggles remain unimplemented; no fake or nonfunctional toggle is
exposed. No game files or proprietary artwork committed.

## Map prompt variants and focused capture

Owner screenshots confirm ENT/BSP/SPC on the career map, but Quick
List uses another gray Plus image, Zoom In uses R, and Zoom Out uses
L. The shipped Classic bindings are Plus=Escape/Tab, R=Up, L=Down;
the replacements must show those keys, not R/L letters. Contact sheet
inspection of 112 distinct decoded textures up to 128x128 from the
two prior capture ZIPs did not reveal the three remaining variants.
No unverified texture fingerprints have been added to the pack.

With UC_PC_TEX_CAPTURE=ON and UC_PC_TEX_CAPTURE_DIR set, F7 captures
small draw-referenced textures (each dimension <=128) into a fresh
prompts-N folder. It allows up to 512 unique IDs and 32 MiB RGBA
data over three frames or five seconds. This is a size filter, not
a semantic UI detector. F9 retains the general capture mode.
Duplicate IDs no longer consume or prematurely exhaust the budget.
Capture can stall briefly and misses larger atlases or EFB copies.
Existing artwork overrides may be visible in captured images.

Validation: all four patch anchors matched pinned WiiKit video.cpp
exactly once; F7 was not assigned in the shipped key profile or the
inspected renderer patches. Mock C++17 ASan/UBSan tests of the capture
loop passed for size filtering, repeated IDs, count/byte limits,
frame/time limits and unchanged F9 size behavior. No full renderer
compile or new Windows capture verified. The three actual texture
replacements await their decoded images.

## Eight-button pack: map prompts

Owner map-captures.zip contains four valid 32x32 PNGs, three distinct
decoded RGBA textures. FNV-1a fingerprints:
- R, capture-1/77: 0a361cf79c1a5628 (Up arrow).
- Gray Plus, capture-1/78 and capture-2/78: f773efb419f8ed22 (ESC).
- L, capture-2/89: 5f662c333966ae35 (Down arrow).

V2 pack extends the original five-slot prefix byte-for-byte, appending
R, gray Plus and L in that order. Full size 43680 bytes, stride 5460.
The existing UC_PC_PROMPT_ART setting and local filename remain.
Loader and launcher accept exactly 27300 or 43680 bytes; the selector
bounds its scan by the actual accepted length. Existing five-icon
packs remain usable. No key binding changes, no game texture archives
modified. New graphics are derived from independently authored PC
art, not the captured Wii images. The gray Plus reuses the ESC art.

Validation: capture archive integrity and duplicate decoded fingerprint
checked locally; replacement ZIP verified and legacy prefix identical.
Exact committed selector header and test passed Clang C++17 -O2 strict
warnings and ASan/UBSan, including all eight slots, legacy five slots,
rejection of new hashes with legacy pack, invalid lengths and unknown
hash. Loader and launcher integration source-reviewed, not executed.
Actual Windows build and map appearance remain pending. As before,
shared texture substitutions are not active-device-aware and apply
wherever exact matching contents occur. Escape/Tab both remain mapped
to Classic Plus; Up/Down are shared driving and map controls.

## V3 prompt art and dedicated exit action

At owner request, V3 changes only slot 6 (gray Plus, Quick List) from ESC to TAB; all seven other slots remain byte-identical to V2. Same 43680-byte format and local filename. Archive integrity verified. The existing Plus=Escape,Tab binding remains: Esc pauses during gameplay; in other contexts it can still invoke the same guest Plus action as Tab. This is a label change, not context-aware input routing. F10 now opens a dedicated exit confirmation, also reachable through the new Exit game button in the F1 host graphics dialog. Cancel is the default for Enter/Escape; only explicit confirmation triggers the existing renderer quit flag and host exit path. That path uses std::_Exit, not guest save-and-quit; finish saving before exiting. F11 remains unchanged. Launcher advertises F10. Exact committed graphics header passed C++17 mock SDL ASan/UBSan tests for confirm, cancel, close, dialog failure, F1 exit and regression of tint, window size and VSync. All host renderer patch anchors matched pinned source in a sequential source check. Full Windows compilation, visual test and exit behavior remain pending. No new guest bindings or proprietary assets committed.

## Nine-button pack (V4)

Owner Quick List screenshot shows the prior replacements (including both
zoom arrows) and the remaining Minus prompt beside Random Race. The
owner supplied tex_0000008D_32x32.png; its decoded RGBA FNV-1a is
39a282705a1b7ea0. The shipped Classic Minus binding is R. V4 appends
an independently drawn R keycap to the unchanged eight-slot V3 pack
(49140 bytes total, including the existing TAB art). The loader, selector
and launcher accept all three exact lengths: 27300, 43680, 49140.
ZIP integrity and V3 prefix verified. Exact committed selector and test
blobs compiled locally with Clang C++17 strict warnings and ASan/UBSan;
all nine slots, both earlier sizes and invalid lengths passed. Loader
and launcher source-reviewed; full Windows compilation and the R icon's
actual appearance are pending. Shared-texture and custom-binding caveats
remain; no input changes or original captured art committed.

## Two keyboard driving presets

Owner requested a WASD alternative for a friend. The default arrows
profile file is untouched. The new undercover_pc_keys_wasd.txt swaps
the four driving keys with the four D-pad navigation keys in the
Classic Controller section. C remains a camera/D-pad-left alias.
W/S are the original R/L pedal actions, A/D are left stick steering.
Arrow keys now navigate menus and activate the corresponding D-pad
actions. Other bindings and Wii Remote fallback are unchanged.
Map zoom follows the R/L bindings, so the WASD artwork replaces
the two map shoulder prompts with W and S. Seven remaining V4 slots
are byte-identical. Independently drawn WASD keyboard panel has the
same dimensions and layout as the Arrow panel.

Launcher dropdown keyboard_preset=arrows|wasd persists in the existing
INI; the parser accepts the preference and defaults to arrows. The
launcher selects the explicit --keys file and matching artwork paths,
not a new guest-input runtime. Direct manual command-line launches
still use their explicit --keys argument, regardless of the INI
preference. WASD requires local undercover_keyboard_wasd.rgba (349524
bytes) and undercover_pc_prompts_wasd.rgba (49140 bytes); the launcher
rejects missing/wrong-length assets instead of silently displaying
the wrong driving keys. Existing arrow assets and paths are unchanged.
The new owner-local undercover_wasd_art.zip has only those two files.
No original captured images committed.

Validation: exact committed settings header and new parser test
matched local git blob hashes and passed Clang C++17 strict warnings
and ASan/UBSan, covering missing/default, both presets, existing HUD
setting, invalid/empty/duplicate preset. Compared both Classic profiles:
only eight bindings differ, and each of WASD appears in exactly one
Classic binding in the alternate file. Checked artwork mip lengths,
ZIP integrity and all seven unaffected prompt slots byte-for-byte;
visually reviewed preview. Launcher source reviewed, not run under
Windows PowerShell/WinForms. Windows compilation, keyboard driving,
navigation, UI callout fit and actual map zoom remain unverified.
Restart required. HUD revision 5 visually accepted by owner; no HUD
changes in this feature.
