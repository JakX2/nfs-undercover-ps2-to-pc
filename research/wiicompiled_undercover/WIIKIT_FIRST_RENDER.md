# WiiKit first rendered original Undercover screens

December 4, 2026. Previous baseline b0e0cc7 reached original main and
headless frontend loading, fixed the KPAD 176-byte status ABI, and
reconstructed all original disc containers.

## SDL and actual renderer

Owner-provided SDL-main.zip is SHA256
255f4494e62f593273a2dc7fda8b279df49f6e762021394b5db48ab618506abe;
archive comment identifies af65db009709c9e146052b8734dd2864949fcd5f.
Headers identify SDL 3.5.0 (development snapshot, not a stable release).
It compiled and installed locally. Desktop X11/Wayland development headers
are incomplete, but the installed Mesa EGL and desktop OpenGL drivers work.
Use SDL's actual offscreen backend and the supplied SDL OpenGL headers;
small forwarding headers supply the missing system GL header paths.
No fake GL implementation, no interpreter, no replacement of game logic.

The verified core (180 objects) and hardware/runtime (12 objects) are
linked with the upstream video.cpp, audio.cpp and gxshader.cpp. The
headless output stub is not linked. The original strict disc read patch
and Undercover KPAD game layer remain active. The renderer is compiled
at -O2, the existing guest code at -O0; this is a functional baseline,
not a performance measurement.

The host reports llvmpipe LLVM 19.1.7 and Mesa 25.0.7-2, OpenGL 4.5 core.
SDL video uses a real EGL offscreen surface; captured window pixels are
read back by WiiKit's own PNG dump path. No physical display or GPU
performance verification took place.

## Original render run (45 seconds, no audio output)

Timed exit 0. Upstream renderer reported 1,734 rendered frames, 2,202
presents, 176,595 renderer draws, eight shader programs linked.
Guest GX reported 1,735 frames, 234,871 draw commands, 3,414,304
vertices, 27,210 display lists, 12,895 EFB copies and 465 draw-done
events. The guest/renderer/present counts are different measures.

Private frame captures at 640x480 were visually inspected:
- Original Wii Remote wrist-strap warning (presentation 180).
- Undercover's controller configuration screen with the Accept + prompt
  (presentation 2160).
The safety screen and controller help text are legible, with original
graphics. This is a genuine first rendered game startup result. It is
not proof that all graphics are correct, that the main menu is reachable,
or that gameplay works.

## Input attempt and next blocker

Use existing upstream WIIKIT_PAD scripted button input (no guest patch).
A 75-second requested test with periodic Plus/A presses exited early
with status 139. A separate late-Plus run with SDL dummy audio also
failed with status 139. Both reported the same unresolved indirect call
to 0x904E07AC in MEM2 from SNDAEMSI_timerupdate, reached through
SNDSYSI_variabletimerservice and SNDDRV_thread. The controller
configuration screen was captured but successful acceptance and
main-menu entry were not verified. The failing callback should be
traced to the original timer-list producer; no null-memory mapping,
callback skipping, or fabricated function registration has been used.
The reason for the invalid target and the termination status still
require investigation.

## Reproduction on a private Linux workspace

First generate the original translation following the core-link baseline.
Install Clang, CMake, Ninja, Python 3.11+, Mesa software GL and EGL.
The renderer wrapper refreshes core and headless runtime objects,
re-runs the actual KPAD canary test, builds SDL and links the real
renderer. The wrapper was run successfully using the existing local
private translation/SDL workspace; this is not a clean Windows build.

```sh
python research/wiicompiled_undercover/render_build.py \
  --generated /private/uc/generated --runtime /private/uc/wiikit/runtime \
  --core-build /private/uc/core-build --headless-build /private/uc/headless \
  --sdl-archive /private/SDL-main.zip --sdl-work /private/uc/sdl \
  --build /private/uc/render --jobs 3

mkdir -p /private/uc/frames
SDL_VIDEODRIVER=offscreen EGL_PLATFORM=surfaceless LIBGL_ALWAYS_SOFTWARE=1 \
  LP_NUM_THREADS=3 /private/uc/render/wiiboot-render /private/uc/disc \
  --symbols /private/uc/generated/symbols.tsv --no-audio --scale 1 \
  --window 640x480 --aspect 4:3 --dump /private/uc/frames \
  --dump-every 60 --watch 10 --quit-after 45
```

All original game data, translated code, linked binaries, screenshots,
shader caches and detailed raw logs remain in the private workspace
and are not committed. Windows native linking, real audio output,
interactive main menu, race loading, and fidelity/performance remain
unverified. Hosted CI private Drive authentication is still unresolved.
