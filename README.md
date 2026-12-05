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

The following milestones describe priorities, not promised release dates or completed features. Features may move between versions according to compatibility and testing results. Keep the public test baseline stable while developing new functionality separately.

### Alpha 0.1.x — Public testing and stabilization

**Priority: make the existing game reliable and easy to install.**

- [x] Publish the first playable native Windows test build through GitHub Releases.
- [x] Provide a graphical installer, local game extraction and automatic toolchain setup.
- [x] Add ISO/WBFS/RVZ image selection, runtime DLL staging and both keyboard artwork sets.
- [ ] Verify clean installations on PCs without preinstalled development tools, across NVIDIA, AMD and Intel graphics hardware.
- [ ] Test career progression, save/load, race rewards, restarts, garage/customization, police pursuits and extended free roam.
- [ ] Fix startup crashes, missing dependencies, input issues, audio regressions and display bugs reported by testers.
- [ ] Improve installer diagnostics, disk-space checks, recovery, update and uninstall behavior; investigate unsigned-installer security warnings and code signing.
- [ ] Establish a reproducible compatibility and performance test matrix.

### Alpha 0.2 — PC enhancements and restored content

**Priority: improve presentation and usability without changing original gameplay.**

| Feature | Status | Priority |
| --- | --- | --- |
| Player vehicle LOD_A | Experimental | High |
| Traffic high-detail bodies and wheels | Partially verified | High |
| Opponent high-detail bodies and wheels | Partially verified | High |
| Police high-detail bodies and wheels | Partially verified | High |
| Unified High Quality preset | Partially implemented | High |
| Extended world draw distance | Pending | High |
| Extended vehicle draw distance | Pending | High |
| Unified soundtrack across districts | Planned | High |
| Custom soundtrack support | Planned | High |
| GX rendering stability | Needs improvement | High |
| Performance optimization | Ongoing | High |

These statuses refer to the active development branch, not features shipped in Alpha 0.1. Owner Windows tests have confirmed LOD_A body selection for eight traffic types, LOD_B body selection for six opponent types and the standard police cruiser in supported configurations. Higher-detail wheel selection is only partially verified; the complete fleet, damage states, visual fidelity, memory use and performance still need validation. The High Quality preset is being developed with original-quality fallbacks.

Soundtrack enhancements will retain original menu, race and pursuit transitions, with optional custom music supplied by the user. Sustained 60 FPS remains a performance target rather than a verified result.

**Additional restored-content research**

| Feature | Planned work |
| --- | --- |
| Photo mode | Investigate surviving original photo-mode camera, pause and frontend code. Check for the corresponding frontend resources; use Carbon PC's photo mode as a reference where needed. Target pause-menu access, car orbit/free camera, FOV, HUD hiding and full-resolution screenshots. |
| Menu cover car | Investigate restoring the PS2/Rose Largo-style Porsche 911 GT2 livery in the main menu. Preserve the Wii livery as an option and avoid altering unrelated career or customization presets. |

The alternate Porsche livery is a reported original-version difference. The photo-mode investigation has identified relevant surviving code references, but a working photo mode, compatible assets and a safe activation path have not been established. None of these enhancements should be presented as shipped until tested.

### Further PC enhancements

| Feature | Description |
| --- | --- |
| Shadow quality | Investigate higher-resolution shadows |
| Texture filtering | Anisotropic filtering and improved mipmap selection |
| Anti-aliasing | Optional MSAA or post-process AA |
| Texture replacement | External HD texture support |
| Higher-quality reflections | Investigate original environment mapping |
| Widescreen improvements | Correct remaining stretched interface elements |
| Controller improvements | Native prompts, vibration and remapping |
| Unlocked frame rate | Investigate physics and gameplay timing dependencies |
| Extended graphics settings | Integrate additional options into the launcher |
| Mod support | External asset overrides without modifying original archives |
| Installation utility | Simplify original game extraction and port setup |

These are longer-term research and enhancement targets, not promised Alpha 0.2 features. Preserve original gameplay, timing and presentation by default; make optional improvements available only after compatibility and performance testing.

### Alpha 0.3 — Local and remote multiplayer

**Priority: preserve the original Wii split-screen experience.**

- [ ] Restore and validate original split-screen modes, including up to four local players where supported.
- [ ] Support independent controllers, player assignment, camera/UI behavior and race results.
- [ ] Test remote split-screen via third-party streaming tools (such as Parsec). Steam Remote Play Together compatibility is exploratory, not a promised integration.
- [ ] Investigate native LAN/direct-IP host-client play with separate displays only if technically feasible. The original shared simulation makes this a substantially larger research task than local split-screen.

Dedicated servers, central matchmaking, accounts and a hosted online service are **not planned**.

### Beta — Feature parity and refinement

- [ ] Validate the complete career and original game modes, including save persistence and long-session stability.
- [ ] Broaden controller, graphics hardware and Windows compatibility.
- [ ] Investigate world draw distance, streaming, higher-detail geometry and rendering fidelity with original-quality fallbacks.
- [ ] Improve audio fidelity, accessibility, modding interfaces and user-facing configuration where practical.
- [ ] Resolve regressions from optional enhancements and document tested hardware, settings and remaining limitations.

### 1.0 — Stable native PC port

A reproducible, maintainable Windows port with verified original gameplay, progression and supported game modes, dependable installation and saves, documented compatibility, and optional PC enhancements that do not compromise the preserved console experience.

This is a release-quality target, not a fixed date or guarantee of every experimental feature.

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
