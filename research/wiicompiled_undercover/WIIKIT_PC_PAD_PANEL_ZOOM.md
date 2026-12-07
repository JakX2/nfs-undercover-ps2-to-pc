# Draw-local controller panel zoom

Owner screenshot verifies upright compact panels and callout removal,
but visible art spans only ~433 x 200 pixels on a 1649 x 928 picture.
Enlarging the source texture does not enlarge the original image
geometry. This opt-in renderer pilot applies a draw-local viewport
transform about the projected quad centre, with a small upward shift.
At scale 1.9 the predicted visible artwork width is ~823 pixels
(about half the screenshot width), not a measured Windows result.

No new artwork or game files required. Retain the current prewarped
compact 2097152-byte RGBA files and existing build options including
UC_PC_PAD_PANEL=ON. Reconfigure/rebuild wiiboot. Launch with the
existing panel/preset flags and UC_PC_PAD_PANEL_SCALE=1.9.
Valid range 1.0 through 2.2, default 1.0 (unchanged); invalid input
also returns 1.0. Use 1.6 if too large or 2.1 if more space remains.

The exact original-content texture replacement tags its own Tex
record, clears the tag on any subsequent upload to that record, and
the draw path checks only actively used texture maps. It additionally
requires a single used map, single orthographic piece, compatible
quad/strip/fan/triangle-list vertex count and finite centrally
located projected geometry. Projection mirrors the pinned shader
including viewport signs. Only the viewport changes, so UVs, colors,
vertex data, guest UI geometry, scissor and other state are preserved;
the original viewport is restored after submission and before other
draws. No change to cached guest viewport values. Shared uses of the
same replaced texture that satisfy those guards could also zoom:
this is not an authoritative frontend package scope. Rejecting a
real batched or differently projected panel is possible. Logs
UC_PAD_PANEL_ZOOM applied/skipped are bounded to eight each.

Local standalone header/test compiled and ran Clang C++17 with strict
warnings, ASan and UBSan, passing pivot/size, upward offset, invalid
scale, bounds, NaN and degenerate cases. Tested header SHA256
a6f0cefd1707df609175f125342f834a5fdec1b65e8bd7007952d0b14b06c87e,
test SHA256 4e891429166d7eebcdb3984a80527b9d741b7ffab0ea043a73ee92046da4291d.
Four upstream renderer anchors checked unique against pinned video.cpp.
Complete transformed renderer build and actual Windows appearance
remain unverified. Runtime logs and screenshot needed. No original
game data or translated sources committed.

## Build fix after 5179075

Owner CMake reported a presentation statistics Tex anchor mismatch:
zoom inserted uc_panel before the presentation pass expected the base
struct. Move the zoom include after presentation and before VI patches,
and match the generation-bearing struct instead. Preserve the exact
uc_generation suffix for VI-ready's uc_copy_at extension. Both enabled
and disabled Tex paths were checked using the actual three replacement
pairs; all six zoom anchors were checked against pinned video.cpp and
the existing upload patch fragments. Re-ran the unchanged standalone
zoom test under Clang ASan/UBSan successfully. This was an anchor
composition check, not a full CMake or Windows build. No new artwork
or runtime settings needed.

## Owner visual verification

Owner screenshots after 29f8572 confirm a successful Windows launch,
PS4 title override, and visibly enlarged upright controller panel.
The original title and Done prompt remain visible. At the tested 2.2x
setting, texture edges and small labels look somewhat jagged. No new
art/filtering changes requested in this pass. Shorten the PS4 title
prompt to `Press X to continue`, leaving Xbox, keyboard and original
controller paths untouched. Updated standalone frontend test passed
Clang C++17 strict warnings and ASan/UBSan locally. Windows rebuild
and new title text not yet verified.
