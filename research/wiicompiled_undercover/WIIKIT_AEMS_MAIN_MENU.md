# Native main-menu milestone: dynamically loaded AEMS code

December 4, 2026. Starting from 83715bb, the controller-acceptance crash
in SNDAEMSI_timerupdate was investigated with private runtime probes.
The missing target 0x904E07AC lies inside a relocated original ABKC
audio bank (base 0x904E0680), not inside the main ELF. The original
SNDAEMSI_resolvemodulebank code performs runtime import and class-pointer
fixups and invalidates the instruction cache. A second bank was also
loaded. Both were captured after original relocation. No guest code was
skipped and no captured memory was injected into the game.

Two bank sizes: 240632 and 396484 bytes. Each has three verified class
callback entries. The six straight-line callbacks contain 645 PPC
instructions, including 72 indirect calls into the original dispatch
mechanism. The initial adapter accepts only the observed class layout,
bounded straight-line bodies, known instruction families, unconditional
linked CTR calls and final LR return. It is not a general ABKC loader.

aems_bank.py uses the pinned WiiKit emitter to generate owner-private
native C++. Its patched core checks ordinary static dispatch first, then
the bank adapter. At runtime it checks the actual class pointer, bank
metadata, memory bounds and complete relocated callback bytes, and sets
LR relative to the actual guest callback address. A mismatch retains
the original unknown-target failure. No interpreter or runtime compiler.

## Verified actual runs (Linux x86-64, SDL offscreen Mesa software GL)

- Baseline repeated the original miss, exit 139, after the two banks
  had been resolved. Valid PPC prologue and callback class record verified.
- AOT build, 65-second input run: exit 0, 1870 rendered frames, 3248
  presents, 145315 renderer draws, 38 shader programs. Guest GX:
  1870 frames, 1550953 draw commands, 1415463 display lists.
  Original NFS logo, Undercover loading/title screen and actual 3D
  MAIN MENU with Create a new ALIAS? dialog were visually inspected.
- Separate 100-second test, SDL dummy audio: exit 0, 2214 rendered
  frames, 5336 presents, 323222 renderer draws. No previous bank miss.
  The alias prompt remained open despite scripted A presses. Interactive
  menu navigation, audible sound and career/race loading not established.
- Optional upstream hook capture, independently regenerated original
  translation using aems_hooks.txt, compiled capture layer and AOT.
  Both bank snapshots recovered, all six callback byte ranges match
  prior capture. 65-second run exit 0, 1915 rendered frames, 3567 presents.
- Eight synthetic Python parser/emitter tests passed. Actual native
  synthetic callback compiled with WiiKit's emitter and memory runtime:
  relocated LR correct, modified code rejected, out-of-range target
  rejected. The native guard test used only synthetic PPC words.

All captures, original generated C++, native executables and screenshots
remain private. Only independent implementation and aggregate research
results are committed. The source-only build path still needs integration
with Windows CMake. No Windows SDK/MinGW available in local Linux
environment; hosted Drive authentication remains unresolved. The
first verified menu still shows visual differences/artifacts and needs
comparison against original hardware/Dolphin. No FPS performance claim.

## Reproduction strategy

Generate privately with pinned WiiKit and the added hook list:

    python -m wiikit.recomp ORIGINAL.elf --out PRIVATE/generated --no-comments --hooks research/wiicompiled_undercover/aems_hooks.txt

Link the capture layer with the full hardware runtime, set
UC_AEMS_CAPTURE_DIR to an existing owner-private directory and run
the original startup through the controller confirmation screen. The
hook calls the original resolver before capturing. Build bank AOT files:

    python research/wiicompiled_undercover/aems_bank.py --upstream PRIVATE/wiikit --bank PRIVATE/banks/bank-904E0680.private.bin --bank PRIVATE/banks/bank-9047FA40.private.bin --out PRIVATE/aems-native

Use the actual captured base names; they may differ. Replace the core.cpp
translation unit with the generated core_aems.cpp, add aems_native.cpp,
and link the unchanged hardware/SDL renderer and existing KPAD layer.
Do not place private inputs or generated files in the repository.
The actual tested build reused prior native core/hardware objects and
linked these changed units with Clang. It is a functional diagnostic
baseline, not a release build.
