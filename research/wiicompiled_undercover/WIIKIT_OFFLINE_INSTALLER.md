# Offline Windows installer (private owner-local preview)

The installer packages the already-built native game; no game rebuild, network
fetch, compiler, Python, MSYS2 or Dolphin is needed on the installed machine.
The original game must be supplied by the owner at first launch, as a matching
RX9E69 ISO, RVZ, WBFS or extracted DATA directory. The old public local-build
Alpha installer is unchanged. The new private setup contains game-derived native
code, symbols and owner-local artwork; it is not cleared for redistribution.
Do not upload the installer, payload, profiles, or game-derived files.

## Build on the development PC (CLANG64)

Use a known working nfs-pgo-all.exe and its corresponding generated symbols.
The commands use the existing pinned WiiKit checkout and reuse the official
Python 3.12 environment created for Nitro. If that environment is absent,
create it with py.exe -3.12 -m venv C:/UC-private/extractor-venv instead.
Install the requirements on the BUILD machine only, not the player machine.
Inno Setup 6.3+ and llvm-objdump.exe must already be installed.

    cd /c/UC-private/port-integrated/research/wiicompiled_undercover
    /c/Nitro/extractor-venv/Scripts/python.exe -m pip install -r offline-disc-import-requirements.txt
    /c/Nitro/extractor-venv/Scripts/python.exe build_offline_disc_importer.py --wiikit C:/UC-private/wiikit --output C:/UC-private/offline-extractor
    python -m unittest test_offline_installer.py -v
    python build_offline_installer.py --root C:/UC-private --exe C:/UC-private/nfs-pgo-all.exe --extractor C:/UC-private/offline-extractor/dist/uc-disc-import.exe --payload C:/UC-private/offline-payload --output C:/UC-private/offline-output

Use fresh output paths each time. The extractor builder requires the pinned
unmodified WiiKit checkout (a60fb59). If local tracked changes prevent the
build, use a separate pristine checkout at that exact revision. The installer
builder verifies the extractor's AES/Zstd self-test, stages the transitive PE
imports from the build toolchain and hashes the copied game executable.
Use --prepare-only to stage without Inno Setup. --iscc PATH and --runtime-bin
PATH override the compiler and CLANG64 bin locations. The source checkout
is never modified by staging. Only explicitly named owner-local prompt art,
optional icon/livery, symbols, and the selected executable are copied.
Extractor licenses and SMAA notice are included; complete native DLL license
review and redistribution rights remain unresolved.

Expected private setup: C:/UC-private/offline-output/Undercover-PC-Preview-Setup.exe.
It is unsigned. Install in a new user-writable directory, not the developer
root. Windows 10/11 x64, OpenGL 4.5 driver and Windows PowerShell 5.1 are still
required. Dynamic DLL dependencies and a clean-machine boot are not verified.

## Test on Windows

- Run Setup without a CLANG64 shell and choose a new install path (try spaces).
- Import your own disc image or existing extracted DATA folder. The importer
  validates the DOL/ELF, exact FST layout and sizes, and original ticket/TMD.
  It stages to a temporary directory, then publishes without overwriting an
  existing disc. Do not select an installation directory as the source.
- Open Undercover Settings; choose Recommended or Performance and save.
- Play Undercover uses the same launcher validation and runtime flags via
  the new -PlayNow path; do not directly double-click build-integrated/nfs.exe.
- Verify title, race completion, audio, exit and save/reload.
- Reinstall over the private preview and verify settings, imported game data
  and NAND survive. Uninstall must preserve those user-created files.
- Test disconnected from the internet on a second Windows machine.
- Do not claim multiplayer until a genuine two-player test is completed.

Status: source implementation and original-free regression cases added.
Neither the new frozen helper, actual Inno compilation, installed Windows
boot, nor image extraction have been executed in this session. The original
PGO executable and native runtime source are unchanged.
