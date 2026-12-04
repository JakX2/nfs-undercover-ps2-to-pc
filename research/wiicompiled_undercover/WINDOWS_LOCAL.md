# Owner-local Windows build route (experimental)

The AEMS-enabled Linux runtime has reached the original 3D main menu.
The native Windows executable has NOT yet been built or tested. This
owner-local path avoids the unresolved CI Drive authorization issue.
Only your own original disc and private workspace are used.

## Prerequisites

Install MSYS2 from https://www.msys2.org/ and use its **CLANG64** shell.
Update its packages following MSYS2's instructions. Install:

    pacman -S --needed git mingw-w64-clang-x86_64-python mingw-w64-clang-x86_64-clang mingw-w64-clang-x86_64-cmake mingw-w64-clang-x86_64-ninja mingw-w64-clang-x86_64-sdl3

WiiKit uses GL/glcorearb.h. If this header is unavailable, install the
matching CLANG64 OpenGL headers or use the forwarding header technique
from render_build.py with SDL's own real OpenGL declarations. Do not
substitute a GL stub. OpenGL 4.5 and working GPU drivers are required.

Keep original data, generated source, builds and bank captures outside
the Git checkout, for example in C:/UC-private. Extract the matching
game partition to C:/UC-private/disc using Dolphin. The expected layout
is sys/main.dol, sys/boot.bin, sys/bi2.bin, sys/apploader.img,
sys/fst.bin, files/NFS/(ZDIR.BIN and ZZDATA0..3.BIN), files/opening.bnr,
files/NfsMWRelease.elf and files/NfsMWRelease.dol, with original TMD,
ticket and disc/region metadata. Do not use the UPDATE partition.
The disc validator checks the exact main.dol digest and FST file sizes.

## Stage 1: baseline build with owner-local bank capture

In the CLANG64 shell:

    mkdir -p /c/UC-private
    cd /c/UC-private
    git clone https://github.com/vs-sr-dev/wiikit.git wiikit
    git -C wiikit checkout --detach a60fb598e1e1482be8e674187b088bc5a81cd4f4
    git clone -b research/wiicompiled-undercover https://github.com/JakX2/nfs-undercover-ps2-to-pc.git port
    cd port
    python research/wiicompiled_undercover/wiikit_boot.py --disc-root C:/UC-private/disc
    python research/wiicompiled_undercover/run_wiikit_build.py --upstream C:/UC-private/wiikit --elf C:/UC-private/disc/files/NfsMWRelease.elf --dol C:/UC-private/disc/sys/main.dol --work C:/UC-private/build-work --jobs 4 --aems-capture

The build wrapper requires a new work directory. All compiler logs and
translated game code remain there. A failed stage is not a successful
Windows build. SDL3.dll must be on PATH (CLANG64 shell provides it).

    mkdir -p /c/UC-private/banks
    export UC_AEMS_CAPTURE_DIR=C:/UC-private/banks
    export WIIKIT_PAD='20:+ 22:+ 24:+ 26:+ 28:+ 30:+ 32:+ 34:+ 36:+ 38:+ 40:+ 42:+ 44:+ 46:+ 48:+ 50:+ 52:+ 54:+ 56:+ 58:+ 60:+'
    /c/UC-private/build-work/build/wiiboot.exe C:/UC-private/disc --symbols C:/UC-private/build-work/generated/symbols.tsv --no-audio --watch 10 --quit-after 65

The first run can terminate on the known missing MEM2 callback. Check
that it captured the two original banks. Do not share the bank files or
raw game-derived logs publicly. Actual host/GPU timing may differ.

## Stage 2: recompile the relocated bank code and relink

Use the actual private bank filenames (base addresses may differ):

    args=()
    for f in /c/UC-private/banks/bank-*.private.bin; do args+=(--bank "$(cygpath -m "$f")"); done
    python research/wiicompiled_undercover/aems_bank.py --upstream C:/UC-private/wiikit "${args[@]}" --out C:/UC-private/aems-native
    cmake -S C:/UC-private/build-work/generated -B C:/UC-private/build-work/build -DUC_AEMS_NATIVE_DIR=C:/UC-private/aems-native
    cmake --build C:/UC-private/build-work/build --target wiiboot --parallel 4
    unset UC_AEMS_CAPTURE_DIR WIIKIT_PAD
    /c/UC-private/build-work/build/wiiboot.exe C:/UC-private/disc --symbols C:/UC-private/build-work/generated/symbols.tsv --no-audio --watch 10

Use the controller confirmation screen, observe title and main menu,
and report whether the native Windows build reproduces the Linux
milestone. No distribution or upload of generated binaries/source.

## Verification boundary

The optional CMake layer was configured against the actual translated
ELF and private captured bank sources on Linux, and wiikit_core compiled
successfully (original core.cpp replaced only when UC_AEMS_NATIVE_DIR
is selected). The separate full Linux renderer linked and ran the real
game with these same source components. The above complete Windows
procedure, MSYS2 dependencies, and Windows executable are unverified.
The wrapper option integration is new. No audible audio fidelity,
interactive menu navigation or gameplay has been established.
