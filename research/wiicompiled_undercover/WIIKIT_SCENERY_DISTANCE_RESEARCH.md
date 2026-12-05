# RX9E69 scenery draw-distance experiment (2026-12-05)

Owner-private NfsMWRelease.elf SHA-256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0 verified. No Carbon inputs needed.

## Original behavior

- DrawAScenery (803C1590, 1396 bytes) computes a projected-size-like
  score from camera/instance displacement, an object radius-like value
  and view factors. The branch join at 803C16FC loads 20.0 from
  SDA2 address 807106CC; the comparison at 803C1700 rejects scores
  <=20.0. The earlier behind-camera rejection produces zero.
- Subsequent category/view-specific selection compares the score with
  47, 26 and 34; the ordinary path applies an indexed factor table and
  an additional 8.7 model-selection ratio. These are not world distances
  in meters. Original frustum/preculling flags and model checks remain.
- WhatSectionsShouldWeDraw (803C1BEC) finds a drivable section and
  enumerates its visible section IDs plus other eligible active
  sections. CullView (803C1ED4) supplies a 128-entry short buffer,
  then calls TreeCull for resolved scenery headers. Do not blindly
  increase this capacity or enumerate all sections.
- DetermineStreamingSections (803BDA7C) calls the original
  VisibleSectionManager::GetSectionsToLoad (803C31F4).
  Actual active geometry and streaming availability remain separate
  constraints.

## First reversible pilot

Build with UC_PC_HOST=ON and UC_PC_SCENERY_DISTANCE=ON; this new
build option defaults OFF. Runtime UC_SCENERY_DISTANCE=1.5 or 2
scales the positive projected-size score at the branch join, with
view ID 1 only, original 20.0 cutoff value check, finite representable
result check, and original single-precision rounding. Other strings
or unset keep original behavior. The score is scaled before the
original cutoff and later model-selection branches. The zero reject,
other views, shared constants, model pointers, original resources,
section tables, memory pools and streaming policy are not changed.
The scalar FPR is modified, not its paired second lane.
This is a projected-size multiplier, not a measured world-distance
multiplier. Actual view behavior, FPS and effects on model choice need
owner testing. Higher scores may select more detailed geometry and
increase draw workload; no memory-budget changes are made.

The CMake transformation requires the unique function owner, branch
label and expected original load syntax. The original ELF and the
existing lfs translation pattern were inspected, but the complete
actual generated function was not available. The exact anchor must
match in the real build; otherwise configuration fails closed.
The launcher inherits the environment; no GUI or INI option yet.

## Validation

Exact committed hook blob 42d0e5055fec052da8cec83edd3073c5fc3c5316
matches the locally tested file. A synthetic CMake recomp target
with a minimal PPCContext, the expected branch/load, and mocked
memory reads built with Clang C++17 -Wall -Wextra -Werror,
ASan/UBSan and nonrecovering sanitizer mode. Assertions passed with
unset, 1.5, 2 and garbage environment values, default build option
OFF, secondary view, zero and negative score, NaN, infinity,
float overflow prevention, unchanged paired lane and loaded cutoff.
A deliberately altered instruction anchor was rejected at configure
time. These are synthetic integration checks, not a real game build.

Next owner test: same road/camera and resolution, compare original,
1.5 and 2, especially small roadside props, building silhouettes,
LOD transitions and frame time. If entire world sections still appear
abruptly, investigate the visible-section lists and streaming separately.
No public release changes, no game code/assets distributed.
