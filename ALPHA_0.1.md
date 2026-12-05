# Need for Speed: Undercover — unofficial Windows port, Alpha 0.1 candidate

This is a work-in-progress source-based native recompilation of the Wii
version, not the existing official PC version. Uses the WiiKit static
PowerPC-to-C++ toolchain and native host runtime. It does not need Dolphin
to run, but does require a matching original game extraction to build.
No game executable, original game files, generated C++ or game-derived
Windows executable are supplied. Do not share those files.

Gameplay baseline: 6800506797d99557a7b8f7b771804b24522ab909.
WiiKit pin: a60fb598e1e1482be8e674187b088bc5a81cd4f4.
Release branch: release/alpha-0.1. No final release/tag published yet.

## Supported inputs and environment

- Matching Wii RX9E69 (NTSC-U) revision only. The setup checks exact
  original DOL and symbolized ELF hashes and the extracted FST hierarchy.
  Region ID alone is insufficient; PAL/PS2/official PC builds are not supported.
- Windows x64, OpenGL 4.5-capable GPU and current graphics drivers.
- MSYS2 CLANG64, native Python 3.11+, Git, Clang, CMake, Ninja, SDL3.
  Build memory and disk requirements have not been independently measured.
  Start with four parallel jobs; lower if memory pressure occurs.
- Separate local workspace outside your existing development build. Use
  a short ASCII path such as C:/UC-alpha. Back up saves before any migration.
- Original console fonts and DSP coefficients are not distributed. Existing
  runtime fallbacks are used when they are absent; accuracy is not guaranteed.

## Install from a fresh directory

1. Install MSYS2 from https://www.msys2.org/ and update it according to
   the official instructions. Open the **CLANG64** shell and install:

       pacman -S --needed git mingw-w64-clang-x86_64-python mingw-w64-clang-x86_64-clang mingw-w64-clang-x86_64-cmake mingw-w64-clang-x86_64-ninja mingw-w64-clang-x86_64-sdl3 mingw-w64-clang-x86_64-headers mingw-w64-clang-x86_64-llvm

   The headers package contains GL/glcorearb.h:
   https://packages.msys2.org/packages/mingw-w64-clang-x86_64-headers

2. From your own matching Wii disc, extract the DATA partition into
   C:/UC-alpha/disc. Dolphin's disc filesystem extraction is one way
   to prepare this tree; do not extract just the UPDATE partition or
   individually unpack the NFS archives. Preserve the original hierarchy:

       C:/UC-alpha/disc/
         sys/
           boot.bin
           bi2.bin
           apploader.img
           main.dol
           fst.bin
         files/
           NfsMWRelease.elf
           NfsMWRelease.dol
           opening.bnr
           NFS/
             ZDIR.BIN
             ZZDATA0.BIN
             ZZDATA1.BIN
             ZZDATA2.BIN
             ZZDATA3.BIN

   Keep any original TMD, ticket and disc/region metadata in their
   extraction locations. No placeholder or substituted files.

3. In CLANG64:

       mkdir -p /c/UC-alpha
       cd /c/UC-alpha
       git clone --single-branch -b release/alpha-0.1 https://github.com/JakX2/nfs-undercover-ps2-to-pc.git port
       cd port
       python research/wiicompiled_undercover/alpha_setup.py --root C:/UC-alpha --check-only
       python research/wiicompiled_undercover/alpha_setup.py --root C:/UC-alpha --jobs 4

   Do not run these commands against your existing UC-private directory.
   Setup refuses to overwrite previous setup/build/config/save outputs.
   Both keyboard artwork sets are bundled in the source checkout. Setup
   verifies the ZIP and every RGBA member by SHA-256, rejects conflicting
   existing files, and installs the five exact files after linkcheck.
   No separate artwork download or extraction is required.
   It downloads only the pinned open-source WiiKit repository, then
   compiles the original game locally, discovers audio banks in the
   original archives, configures the PC feature flags, builds wiiboot
   and linkcheck, and validates the linkcheck count. Logs stay private
   under build-work. A failure stops the sequence; inspect the relevant
   log locally, retain the disc and existing installation, and use a
   fresh root for another clean attempt. Do not upload generated game
   files, raw logs or executable.

4. After successful setup, open C:/UC-alpha/Play Undercover.cmd from
   Explorer. It invokes the launcher with a relative path to the app-local runtime
   DLL directory. Select 16:9 if desired, then Wide or Edge HUD and
   the keyboard preset. Click Play. MSYS2 is needed for compilation; running without it remains a clean-PC
   validation requirement. You no longer need build commands to launch.

## Included PC features

Owner-tested Windows gameplay, working audio, race completion and PC
launcher. Both Arrow and WASD driving presets have matching artwork
and menu navigation. HUD Edge moves the single-player HUD 64 UI units
outward and 32 down; Original and Wide remain available. Original
16:9 game mode, high-resolution EFB rendering, Speedbreaker tint
toggle, optional motion blur suppression, fullscreen toggle and host
exit confirmation are present. Original physics/game logic and data are
used. No claim of complete career, all language/controller combinations,
or identical rendering/audio on every system.

Controls: Arrow preset uses arrows for driving and WASD for D-pad/menu
navigation. WASD preset swaps those clusters. Enter accepts, Backspace
goes back, Space is the original Y action, C changes camera, Escape
pauses; Tab is an alias of Classic Plus. F1 opens host graphics settings,
F10 requests exit confirmation, F11 toggles fullscreen. Original
controller menu art is not automatically device-aware. Keyboard
preset changes require restart. Dedicated to switch.

## Known limitations and testing checklist

This is an alpha, not a feature-complete release. Performance varies
by scene, resolution, drivers and CPU. Original district music rules
remain unchanged. Full-career, save/load, pursuit, all race types,
audio fidelity, other languages, split-screen, ultrawide and gamepads
need further testing. Offline audio discovery may miss compressed
or otherwise unobserved callback banks. No runtime interpreter fallback.
The translation contains previously reported unresolved switch tables
and unsupported words; a successful linkcheck is not proof every
original function executes correctly.

Before a public release:
- [ ] Fresh Windows build and linkcheck with this exact installer.
- [ ] Fresh NAND: title, new career, free roam and completing a race.
- [ ] Save, exit, reload and continue progression.
- [ ] Both keyboard presets, artwork and menu navigation on a new install.
- [ ] Edge HUD in a race and pursuit; map/markers stay aligned.
- [ ] Audio transitions, engine sound and race restart.
- [ ] Second Windows PC with different hardware and no developer files.
- [ ] Confirm project license/distribution rights and third-party notices.
- [ ] Attach only approved source/artwork; no game-derived binaries or data.

Report the port revision (alpha-install.txt), Windows/GPU/CPU, settings,
steps to reproduce and symptoms. Redact personal paths and never send
game executables, generated code, saves, bank captures or raw game data.

## Candidate preparation validation

Eight setup tests passed locally: artwork integrity,
non-overwrite, command graph, link count gate, failed process/log
handling, launch command generation, bundled artwork installation
and corrupt ZIP rejection. The actual bundled ZIP was used in the tests. The committed installer and
test match the tested blobs. Actual fresh Windows setup and offline
audio gameplay from this exact configuration remain unverified.
The artwork ZIP is tracked in research/wiicompiled_undercover/artwork/.
It was assembled from the three previously prepared
PC artwork packs, checked for exactly five expected mip chains and
verified byte-for-byte against those packs. No new gameplay code or
performance/audio changes in this branch.

WiiKit is MIT-licensed (Samuele Voltan); the pinned checkout includes
its license: https://github.com/vs-sr-dev/wiikit/blob/a60fb598e1e1482be8e674187b088bc5a81cd4f4/LICENSE.
SDL3 and other dependencies are obtained via MSYS2 with their own
licenses. The project currently has no declared root license; the
maintainer must review and approve distribution terms. This guide
does not assign a license to existing code or grant game-data rights.
Unofficial fan project, not affiliated with Electronic Arts or Nintendo.

### Early Wii warning on existing alpha installations

The initial alpha sample INI accidentally disabled the existing verified
startup skip. New installations now use skip_wii_warnings = on. For an
existing install, change that setting in the local undercover_pc.ini
and restart; no recompilation or save reset is needed. The separate
frontend strap-screen resource path is unchanged. Do not bypass its
loading callbacks. Owner retest of the corrected alpha configuration
is pending.

### Portable runtime repair for existing alpha installs

The original generated CMD embedded the build computer's absolute CLANG64
bin path. This can prevent launch on another PC, even when the executable
and disc are present. New setup stages transitive imported non-system DLLs
from the build toolchain beside wiiboot.exe, and generates a relative CMD.
Existing installs can run from the original build machine's CLANG64 shell:

    pacman -S --needed mingw-w64-clang-x86_64-llvm
    cd /c/UC-alpha/port
    git fetch origin release/alpha-0.1
    git checkout --detach origin/release/alpha-0.1
    python research/wiicompiled_undercover/portable_runtime.py --root C:/UC-alpha

The script checks imported DLLs recursively with llvm-objdump, refuses
unresolved or conflicting non-system DLLs, copies matching runtime DLLs
beside wiiboot.exe and backs up the old CMD. No recompilation or save
changes. It excludes Windows system and API-set DLLs. Local synthetic PE
import extraction and staging test passed with the exact committed helper
(blob 0fb8598ffdf695f6eb128961b3336dfdf5bd84f1), including repeat staging,
conflict rejection, and launcher backup. Full Windows execution, the new
installer integration test suite, dynamic DLL dependencies and another-PC
boot remain unverified. The actual original executable's import list is
not available here. Do not publish a compiled game binary, generated
code or game assets; review third-party DLL notices before distribution.

## Graphical setup candidate

The new setup wizard is intended for a clean Windows x64 PC without
MSYS2, Python, Git or CMake installed. It is an alternative to the
manual CLANG64 procedure, not a precompiled distribution of the game.
No original data or game-derived executable is downloaded.

From this branch, Windows PowerShell can open the GUI directly:

    powershell.exe -NoProfile -STA -ExecutionPolicy Bypass -File research/wiicompiled_undercover/undercover_setup_gui.ps1

To build the unsigned standalone setup executable on Windows:

    powershell.exe -NoProfile -ExecutionPolicy Bypass -File research/wiicompiled_undercover/build_setup_exe.ps1

Output: research/wiicompiled_undercover/dist/Undercover-PC-Setup.exe.
The wrapper embeds the GUI script and uses Windows PowerShell 5.1;
the wrapper does not contain proprietary assets or game code. The
original-free Alpha setup wizard workflow parses the two PowerShell
scripts, runs synthetic tests, compiles the EXE and uploads the EXE
and its SHA-256 manifest as a candidate artifact if successful.

Select your own matching RX9E69 .iso, .wbfs or .rvz, a new empty local
folder with a short ASCII path without spaces, and 1–16 compiler jobs
(default 4). Keep the original image outside the install directory.
Close other MSYS2 sessions first: upstream core-package updates can
close MSYS2 processes. The wizard downloads the official 2026-11-20
MSYS2 installer (pinned SHA-256), installs an isolated toolchain in
the selected folder, updates through signed pacman repositories,
fetches the exact port commit 7acd82524c86eb6c621022aab2cc721fb749e2fd
and pinned WiiKit, extracts the original image, verifies its DOL and
ELF and builds the game using the existing alpha installer. Its
separate worker reports stages and keeps output in setup-logs and
build-work. The existing alpha backend stages runtime DLLs, bundled
keyboard artwork, config and the relative launch command. A desktop
shortcut is optional. No global PATH changes; no overwrite of a
nonempty installation. On error, retain private logs and use a
fresh directory for a new attempt.

MSYS2 documentation: https://www.msys2.org/docs/installer/ and
https://www.msys2.org/docs/updating/. The package set is rolling,
not a pinned toolchain snapshot; only the initial MSYS2 installer,
port commit and WiiKit revision are pinned. The first core update
may close its shell; a new shell is used for the second full update.
ISO/WBFS/RVZ accepted; WIA, alternate revisions and languages have not
been qualified. RVZ requires Python 3.14 with compression.zstd (provided
by the current CLANG64 Python package). A valid extracted FST, DOL and ELF identity do not
authenticate every resource byte. The GUI has stage-level progress
(not an estimated percentage), no cancellation/resume of an active
build, no signed setup EXE or uninstall wizard. The toolchain remains
in the chosen installation directory. The private disc extractor
checkout is currently separate from the build's WiiKit checkout.

Validation: 5/5 original-free FST and exact-read tests passed locally
against the exact committed blobs 1ce20b607c2ee3d1063435ce8606f1a0e1410153
and 4bf2e9e70a4552c24446c5daf643ebd214d8e09b (unused disc validator
import stubbed in that isolated test only). No actual disc extraction,
PowerShell worker execution, package installation, EXE compilation
or complete clean Windows GUI install has been verified locally.
Check the workflow result before distributing the candidate EXE.

### RVZ installer candidate

The GUI picker and worker accept .rvz alongside .iso and .wbfs. The
extraction backend uses the existing pinned WiiKit reader and requires
Python 3.14 compression.zstd for RVZ. Existing DOL/ELF, filesystem and
extent checks remain unchanged. The GUI pins the updated extraction
commit. Added a mocked RVZ CLI dispatch test; this does not verify
actual RVZ decoding or a complete owner-image extraction. Test the
owner's original RVZ locally before declaring format support verified.
