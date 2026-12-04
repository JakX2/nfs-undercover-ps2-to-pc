# Offline AEMS AOT discovery

Research references: WiiKit RSO module mapping (a60fb598), Wii Recomp
module identity/relocation/dispatch (f4b48b4a), and WiiCompiled overlay
translation (6b06f730). The Drive copies of WiiKit and Wii Recomp have
matching ZIP revision comments. No code from the other recompilers
was incorporated. Wii Recomp's interpreter fallback is not used.

## Original owner data evidence

Scan all four ZZDATA archives locally for ABKC, validate size, version,
class extent and layout, then resolve only the function fixups identified
in the original SNDAEMSI_resolvemodulebank. The RX9E69 DOL's verified
import table maps 39 indices to executable addresses. Function fixup
entries address adjacent lis/ori immediates. The two frontend captured
banks match the computed fixups (18/18 and 54/54); all six parsed
callback bodies and bank metadata match exactly. Remaining original
data/class fixups are still performed by the game's own loader.

Original archive scan: 373 magic occurrences, 352 validated candidates,
352 distinct banks, all in ZZDATA2.BIN. 464 callback entries, 451670
instruction occurrences, 59435 function fixups. 73 unique native code
bodies after deduplication (71749 instructions). Every callback retains
the existing full relocated-code and metadata checks, including current
bank-relative entry and guest LR. No runtime interpreter, no injected
snapshots, no audio bypass.

Verified: 14/14 synthetic Python tests (8 previous plus 6 new), original
archive generation, both captured bank comparisons, native Clang
compilation and Linux link with the existing DSP restart and WiiKit
runtime objects. Original gameplay execution of the expanded library
and Windows optimized build remain unverified. The scan does not
guarantee coverage of banks hidden in compressed/other formats or
future code that the original loader modifies differently.

## Owner retest

Use a new private output folder, preserving the existing capture build:

    git pull --ff-only
    python research/wiicompiled_undercover/aems_offline.py --upstream C:/UC-private/wiikit --disc-root C:/UC-private/disc --out C:/UC-private/aems-native-offline
    cmake -S C:/UC-private/build-work/generated -B C:/UC-private/build-work/build -DUC_AEMS_NATIVE_DIR=C:/UC-private/aems-native-offline
    cmake --build C:/UC-private/build-work/build --target wiiboot --parallel 6

Keep existing captured banks privately as a fallback. Launch as before,
with capture disabled or directed to a new directory. Report any new
unresolved callback or loading error. The current snapshot capture can
overwrite a previous bank at the same address; this offline path does
not rely on address-keyed capture history. Do not commit generated code,
game files or owner-private snapshots.
