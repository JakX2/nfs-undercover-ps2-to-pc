# First playable Windows baseline and AEMS integration (2026-12-04)

## Owner-tested baseline
The owner reached the original 3D frontend on Windows at approximately
60 FPS, then in-race driving, HUD, collision effects and progress. The
DSP AX reset patch enabled the race sound reinitialization. Claude's
local diagnostics identified a false rejection when the relocated code
matched exactly but the bank's total payload size differed. Claude's
size relaxation and the owner's archived capture union enabled playable
races with audible audio. The owner reported no severe frame drops in
the final run; the captured build reported 26 banks, 41 callbacks,
18448 instructions, and an observed in-race 43.9 FPS. This is not a
whole-game compatibility or sustained-performance benchmark.

## Integrated changes
Preserve the exact callback bytes, class pointer, record count, version
and code extent checks, while allowing different valid payload sizes.
The live bank must cover the code, remain within MEM2 and satisfy the
existing 16 MiB parser limit. UC_AEMS_DEBUG=1 reports candidate failures
only on a terminal miss; successful later candidates cause no output.
No interpreter fallback or skipped guest sound logic.

Capture now uses bank-XXXXXXXX-FINGERPRINT.private.bin. The fingerprint
is FNV-1a 64-bit for naming, not authentication. Exclusive creation
prevents overwrites; if the name exists the file must match exactly.
Collisions or failed writes stop rather than replacing earlier data.
The snapshot parser accepts both old and new names; older external
diagnostic scripts may require a filename regex adjustment.

## Verification on Linux
- 16/16 Python and generated-C++ regression tests passed (including
  native synthetic dispatch and actual capture-hook source with a
  synthetic resolver). Changed payload sizes accepted, altered code,
  bad pointers and out-of-bounds sizes rejected; success stays quiet.
- Synthetic address reuse preserved two different snapshots and
  suppressed identical repeats; forced fingerprint collision refused
  without changing the existing file.
- Two original captured frontend banks accepted with mixed old and new
  filenames. Full offline generation reproduced 352 banks, 464 entries,
  73 unique code bodies and 59435 fixups.
- Integrated offline generated C++ compiled and linked with the existing
  Linux runtime objects. An original game run with SDL offscreen and
  dummy audio exited 0 after 65 seconds, reaching the rendered 3D menu
  with the alias prompt (1928 renderer frames, 3613 presents).
- The capture-hook revision compiled and linked on Linux. Its Windows
  exclusive-create path and the integrated offline race/audio test
  are not yet verified.

## Isolated owner retest
The owner has uncommitted local patches. Do not reset or pull over them.
Use a fresh detached worktree at the integrated branch and a separate
CMake build directory. Reuse the private generated translation and
original disc files, but configure WIIKIT_EXTRA to the new worktree,
enable UC_AEMS_CAPTURE, and point UC_AEMS_NATIVE_DIR to a new offline
output directory. Run without --no-audio. If needed, use a fresh capture
directory and UC_AEMS_DEBUG=1 for terminal misses. Preserve the working
26-bank executable, archives, build configuration and local patches.

Offline discovery covers raw validated banks in the four ZZDATA files,
not guaranteed all compressed or other executable resources. Verify
race loading, audible output, different races and career independently.
