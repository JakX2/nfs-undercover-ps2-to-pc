# Offline Windows installer (private owner-local preview)

The installer packages the already-built native game; no game rebuild, network
fetch, compiler, Python, MSYS2 or Dolphin is needed on the installed machine.
The original game must be supplied by the owner at first launch, as a matching
RX9E69 ISO, RVZ, WBFS or extracted DATA directory. The old public local-build
Alpha installer is unchanged. The new private setup contains game-derived native
code, symbols and owner-local artwork; it is not cleared for redistribution.
Do not upload the installer, payload, profiles, or game-derived files.

## Build on the development PC (CLANG64)

Use the verified, overlay-corrected development executable at C:/UC-private/build-integrated/nfs.exe and its corresponding generated symbols. Preserve nfs-pgo-all.exe as the earlier performance reference; do not package it in place of the corrected executable. The installed copy can be removed without affecting this development path.
The commands use the existing pinned WiiKit checkout and reuse the official
Python 3.12 environment created for Nitro. If that environment is absent,
create it with py.exe -3.12 -m venv C:/UC-private/extractor-venv instead.
Install the requirements on the BUILD machine only, not the player machine.
Inno Setup 6.3+ and llvm-objdump.exe must already be installed.

    cd /c/UC-private/port-integrated/research/wiicompiled_undercover
    /c/Nitro/extractor-venv/Scripts/python.exe -m pip install -r offline-disc-import-requirements.txt
    /c/Nitro/extractor-venv/Scripts/python.exe build_offline_disc_importer.py --wiikit C:/UC-private/wiikit --output C:/UC-private/offline-extractor
    python -m unittest test_offline_installer.py -v
    python build_offline_installer.py --root C:/UC-private --exe C:/UC-private/build-integrated/nfs.exe --extractor C:/UC-private/offline-extractor/dist/uc-disc-import.exe --payload C:/UC-private/offline-payload-v2 --output C:/UC-private/offline-output-v2

If the frozen importer is already built and self-tested, reuse it and skip the
requirements/install-importer commands. No game recompilation is needed for
repackaging a known-working executable. Use unused directory names if v2 exists.
The builder prints UC_PAYLOAD_OK with the game executable SHA-256 and
UC_INSTALLER_OK with the final installer path. The default INI is copied from
the checkout, not from an existing installed game. The corrected default is
skip_wii_warnings = on.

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

Expected private setup for the command above: C:/UC-private/offline-output-v2/Undercover-PC-Preview-Setup.exe.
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
- Two-player car selection and a brief split-screen race were owner-tested with keyboard and controller. Verify full multiplayer race completion, rematches, Player 2 bindings and prompts, and frame pacing.

## Owner validation (December 8, 2026)

The owner compiled the offline package, installed/imported game data and
successfully launched and played it on Windows. The first package exposed
a wrist-strap warning and remaining missing-string overlays. Default INI
and scoped overlay fixes were committed, the corrected executable was
owner-tested, and the installer was regenerated from that development build.
The corrected installation log confirms UC_DISC_VERIFIED and suppression of
both A6D27C83 and 545570C6; the owner also confirmed the warning is gone.
Two-player car selection and split-screen racing work in a brief mixed-input
test. Player 2 mapping remains a limitation. Controlled performance comparison,
all input formats on other PCs, offline clean-machine testing, dependency-license
review and upgrade/uninstall preservation are still outstanding.

The original PGO reference should be retained separately. No public release
number or completeness claim is assigned. The current installer template retains
its existing internal AppVersion metadata; this is not a new public version.
See [Player guide](PLAYER_GUIDE.md) for user-facing instructions.
