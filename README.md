# Need for Speed: Undercover (Wii/PS2) → Native PC

**An unofficial native Windows port of the console version of *Need for Speed: Undercover*, based on the original Wii game developed by Exient Entertainment.**

![Status](https://img.shields.io/badge/status-public%20pre--alpha-orange) ![Platform](https://img.shields.io/badge/platform-Windows%20x64-blue) ![Architecture](https://img.shields.io/badge/architecture-Wii%20static%20recompilation-informational) ![Release](https://img.shields.io/badge/release-0.1%20pre--alpha-orange)

## Download and test

**[Download Alpha 0.1 (public pre-alpha test)](https://github.com/JakX2/nfs-undercover-ps2-to-pc/releases/tag/v0.1.0-prealpha.1)** · [Report a bug](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues)

The first public test build is available. The project owner has successfully installed the game using the graphical installer and played the native Windows build. Compatibility across other PCs and full career completion are still being tested.

### Installation

1. Download `Undercover-PC-Setup.exe` and its SHA-256 manifest from the release page. Verify the checksum before running it.
2. Select your own matching **NTSC-U Wii disc image (RX9E69)** in ISO, WBFS or RVZ format.
3. Choose a new, empty installation directory with a short ASCII path without spaces, such as `C:\UC-alpha-gui`.
4. Choose the number of parallel compilation jobs (4 is the default). The setup wizard downloads the toolchain and port source, validates and extracts the game, compiles the native executable and installs its runtime dependencies.
5. Launch from the desktop shortcut or `Play Undercover.cmd`.

No manual installation of MSYS2, Python, Git or CMake is intended to be necessary for this setup route. An internet connection and sufficient CPU, RAM and disk space are required for local compilation. Parallel build jobs affect installation, not in-game performance.

**Important:** this is an unsigned experimental installer, not a finished product. An antivirus/cloud-storage flag has been reported; its precise cause is not established. Do not ignore a security detection. Report the exact warning for investigation. The release executable is the unchanged, checksum-verified Windows CI artifact (15/15 synthetic tests passed). The game itself is not included in the download.

See the [installation guide and limitations](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/release/alpha-0.1/ALPHA_0.1.md) for details.

## Project goals

Preserve the distinctive Wii/PS2 version's world, physics, handling, AI, career, audiovisual presentation and console-exclusive features, while making the game comfortable to play on modern PCs.

The active implementation recompiles the original Wii PowerPC executable ahead of time using [WiiKit](https://github.com/vs-sr-dev/wiikit), with an Undercover-specific runtime and offline AEMS audio-bank compiler. Original game logic runs as compiled host code, with Wii hardware and OS behavior supplied by runtime implementations. The game does not require Dolphin or PCSX2. This is not a mod of the original PC release, nor a complete source-code reconstruction.

Faithful original behavior is the baseline. Optional PC enhancements should preserve the original assets and gameplay wherever practical.

## Current status

| Area | Status |
| --- | --- |
| Native Windows x64 executable | Working |
| Original startup, menus and frontend | Working in owner tests |
| Racing, free roam and race completion | Working in owner tests |
| Audio and licensed music | Working in tested gameplay; broader audio validation pending |
| PC launcher and graphics settings | Implemented |
| Internal resolution scaling, widescreen, fullscreen and VSync settings | Implemented; broader display testing pending |
| PC keyboard controls, arrow/WASD presets and prompt artwork | Implemented |
| Wii startup/console UI cleanup | Implemented; remaining console-specific screens subject to testing |
| Optional motion blur, Speedbreaker tint and HUD positioning | Implemented |
| OpenGL/GX renderer optimizations | Implemented; performance varies by scene and hardware |
| Graphical local-build installer | Owner installation successful; clean-PC compatibility pending |
| Full career progression, saves, police pursuits and customization | Broader validation required |
| Independent multiplayer controllers and original split-screen modes | Not yet qualified |
| Photo mode, enhanced vehicle detail and unified soundtrack | Research / planned |
| Public download | [Alpha 0.1 pre-alpha test](https://github.com/JakX2/nfs-undercover-ps2-to-pc/releases/tag/v0.1.0-prealpha.1) |

Working racing and frontend execution do not establish that every game mode, translated instruction or resource path is supported.

## Development roadmap

The current roadmap focuses on the next development milestone. Priorities are subject to implementation and testing results, rather than a fixed release date. The public Alpha 0.1 baseline remains separate from experimental development.

### Current priorities

| Feature | Status |
| --- | --- |
| Unified High Quality preset | Partially implemented |
| Extended world draw distance | Pending |
| Extended vehicle draw distance | Pending |
| Unified soundtrack across districts | Planned |
| Custom soundtrack support | Planned |
| GX rendering stability | Needs improvement |
| Performance optimization | Ongoing |
| Widescreen improvements | Partially implemented |
| Fix stray `MISSING STRING` text during main-menu song changes | Reported; frontend text/visibility investigation pending |
| Controller improvements | Partially implemented |
| Porsche 911 GT2 livery selector in the launcher (original Wii / PS2-style) | Implemented; owner Windows test passed on development branch |
| Debug car customization menu (F1 toggle) | Implemented; owner Windows test passed on development branch |

The High Quality preset includes ongoing player, traffic, opponent and police vehicle detail restoration. Owner Windows tests have confirmed LOD_A body selection for eight traffic types and LOD_B body selection for six opponent types and the standard police cruiser in supported configurations. Complete fleet coverage, damage and customization compatibility, higher-detail wheels, visual fidelity and performance still need validation.

Preserve original-quality settings and original gameplay behavior. Rendering stability and compatibility testing continue alongside new features.

### After the current priorities

- **Photo mode and free camera:** investigate the original camera and pause systems, camera controls, HUD hiding and screenshots.
- **Installation utility:** improve the existing graphical installer, simplify game extraction and local setup, and validate installation on clean PCs.

These are subsequent development targets, not guaranteed features of the next release.

## Performance

Owner testing on an Intel Core i5-12500H, RTX 4060 Laptop GPU and 64 GB RAM has progressed from roughly 40 FPS to near 60 FPS in lighter gameplay.

| Test or milestone | Reported / estimated FPS |
| --- | ---: |
| Initial gameplay, 1× (640 × 528) | 42.8 |
| Initial gameplay, 2× (1280 × 1056) | 40.2 |
| GX parser cache, 2× | 54.70 |
| GX records with diagnostic profiling disabled, 2× | 56.61 |
| Free-roam screenshot (December 4, 2026) | 59.9 (instantaneous counter) |

These are owner-reported observations and selected manually played sessions, not synchronized replay benchmarks. The final screenshot does not establish a sustained average, internal resolution or minimum hardware requirements. WiiKit's counter tracks XFB-copy events, not independently verified unique displayed frames. Sustained 60 FPS across the game remains a target.

## Development and technical documentation

- [Active development branch](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/wiicompiled-undercover)
- [Stable Alpha 0.1 release branch](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/release/alpha-0.1)
- [Pinned WiiKit revision](https://github.com/vs-sr-dev/wiikit/commit/a60fb598e1e1482be8e674187b088bc5a81cd4f4)
- [Windows developer build guide](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WINDOWS_LOCAL.md)
- [Native core-link baseline](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_CORE_LINK_BASELINE.md)
- [Playable baseline](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PLAYABLE_BASELINE.md)
- [Offline AEMS audio compiler](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_AEMS_OFFLINE.md)
- [PC graphics research](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PC_GRAPHICS_RESEARCH.md)
- [Renderer profiling](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_RENDERER_PERF.md)
- [PC input](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PC_INPUT.md)
- [Earlier technical README and detailed milestones](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/0d17c50137a3e52afa8b55f10b0a20e329610f77/README.md)

Development builds require owner-supplied original game data and the pinned WiiKit source. Keep experimental builds separate from working installations and back up save data. Synthetic tests, native link checks, owner gameplay and cross-PC validation are distinct forms of evidence.

## Earlier research

| Approach | Role |
| --- | --- |
| [NWiiRecomp native runtime](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/wii-native-recomp-preflight) | Earlier Wii startup and hardware/runtime research; not the current playable runtime. [Draft PR #36](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/36). |
| [PS2 native recompilation](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/undercover-ps2-elf-call-index) | Alternative executable analysis and experiments with [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp). |
| [Carbon PC resource bridge](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/33) | Earlier geometry, texture and world-stream research; useful as a reference, not the current port architecture. |

WiiKit remains the active implementation. PS2 and Carbon are secondary comparison sources.

## Testing and feedback

Please report issues with the Windows version, CPU/GPU, game image format and disc ID, installer/game version, relevant settings, steps to reproduce, and exact error text. For installation failures, include relevant sanitized excerpts from `setup-logs` or `build-work`. For performance issues, include resolution scale, scene and whether profiling is enabled.

Do not upload original game data, game-derived executables, generated code, full private logs or personal information.

## Rights and credits

This is an unofficial fan research project, not affiliated with Electronic Arts, Nintendo or the original developers. All original game rights belong to their respective owners.

Public downloads contain independently authored tools, replacement artwork and documentation, not original game executables, extracted assets, generated game-derived C++ or compiled game binaries. Owners must supply their own legally obtained game data. No new project-wide license is granted by this README; upstream components retain their respective licenses.

Thanks to the [WiiKit](https://github.com/vs-sr-dev/wiikit), [NWiiRecomp](https://github.com/NWiiRecomp/NWiiRecomp) and [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) developers, the wider reverse-engineering community, and everyone testing the port.

*Roadmap updated December 5, 2026.*
