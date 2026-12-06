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

**Release distinction:** [Alpha 0.1](https://github.com/JakX2/nfs-undercover-ps2-to-pc/releases/tag/v0.1.0-prealpha.1) is the existing public pre-alpha installer. The following table describes progress on the active development branch, not the contents of that download. Owner-tested means demonstrated on the owner's Windows PC, not certified on every machine or game mode.

| Area | Development status |
| --- | --- |
| Native Windows x64, startup and frontend | Working in owner tests |
| Racing, free roam and race completion | Working in owner tests |
| Audio and original licensed soundtrack | Working in tested gameplay; broader audio validation pending |
| PC launcher and INI settings | Implemented; latest launcher changes need Windows validation |
| Internal rendering resolution | Auto or 1×–4× EFB scale (640 × 528 through 2560 × 2112) |
| Output resolution and display | 854 × 480 through 3840 × 2160 window choices, desktop-borderless fullscreen, VSync and frame queue settings; broader display testing pending |
| 16:9 widescreen and HUD positioning | Owner-tested; current widescreen milestone complete |
| Graphics presets | Original, Performance, High Quality and Custom implemented |
| Texture filtering | Optional 2×/4×/8×/16× anisotropic and trilinear filtering; 16× AF and trilinear activation owner-verified |
| Anti-aliasing | Off, FXAA and reference SMAA 1x; FXAA and SMAA Windows gameplay smoke tests passed |
| Brightness | 70–150% midtone adjustment; Windows frontend smoke test with SMAA passed at 80% and 150%; broader gameplay and persistence checks pending |
| Motion blur | On/off and corrected viewport coverage; corrected default owner-verified at 16:9 |
| Speedbreaker tint | Optional toggle implemented |
| World scenery distance | Up to 2×; owner-tested |
| Vehicle detail and civilian traffic spawn distance | Higher-detail body LODs and up to 2× spawn radius implemented and owner-tested; full fleet validation pending |
| Song notification `MISSING STRING` | Fixed for the identified tuple in main menu, EA Trax and Career submenu |
| Porsche 911 GT2 livery | Original Wii / PS2-style selector owner-tested |
| Debug car customization | F1 toggle owner-tested |
| Windows executable branding | Optional nfs.exe and owner-local icon; Win32 icon assignment confirmed |
| Compact EFB readback | Exact snapshot comparison and gameplay tested on NVIDIA; opt-in |
| Keyboard controls | Arrows/WASD layouts and fixed prompt artwork implemented and owner-tested; latest selector pending Windows test |
| Controller support | SDL/Classic input foundation implemented; physical controller compatibility and prompts not qualified |
| Full career, save/load, pursuits, customization and split-screen | Broader game-mode and regression testing required |
| Graphical local-build installer | Owner installation successful; clean-PC reliability and compatibility remain priorities |

Output resolution is independent of internal EFB scale. The High Quality preset selects 3× EFB, 16× AF, trilinear, FXAA, higher vehicle detail, 2× scenery/traffic and motion blur on. SMAA is an optional manual choice; brightness remains independent of presets. Original-quality settings remain available. The higher-detail vehicle and distance features do not remove all world-streaming, object activation or fleet limits.

Working racing and frontend execution do not establish that every game mode, translated instruction or resource path is supported.

## Development roadmap

### Next development milestone

| Priority | Remaining work |
| --- | --- |
| Performance and frame pacing | Target consistent 60 FPS; investigate GPU/CPU synchronization, VI/XFB selection and repeated presentations, native CPU work, texture processing and remaining GX overhead. Preserve original timing and exact rendering results. |
| Standard PC controller support | Prioritize Xbox One/Series and DualShock 4/DualSense via SDL gamepads. Validate driving, menu navigation, steering, triggers, dead zones, hotplug and vibration, with matching Xbox/PlayStation prompts and controls diagrams. |
| Rendering and display regression testing | Complete brightness gameplay/persistence checks, validate SMAA cost and quality, resizing, resolutions through 4K output, driver/GPU compatibility and remaining visual edge cases. Keep OpenGL as the reference renderer. |
| Launcher and settings | Validate persistence and migration on Windows, the latest device selector, and clean installation. Integrate qualified development features into the release pipeline rather than replacing the existing public build in place. |
| Game compatibility | Test full career progression, save/load persistence, repeated races, pursuits, vehicle customization, audio and multiplayer. |
| Release reliability | Investigate installer/security reports, clean-PC installs, dependency handling, error reporting, build reproducibility and save-data safety. |

### Controller roadmap

The current development launcher exposes Keyboard (Arrows/WASD) and Wii Classic Controller. Classic mode retains original positional mappings and artwork; it is not yet hardware-verified. The custom keyboard editor has been removed from the launcher for now, with its source and previously saved profiles preserved.

- **Xbox and PlayStation:** next controller priority; reuse the existing Classic input bridge with PC-friendly mappings and matching graphics. Analog pedal response is not yet verified.
- **Original Wii Classic:** retain the original layout and diagram; validate compatible adapter/driver and actual hardware behavior.
- **Original GameCube:** original game PADRead/PADClamp path exists; requires a native host PAD service and guest controller detection.
- **Original Wii Remote:** retain original artwork and bindings when supported; actual motion steering and physical sensor integration are still missing.
- **Custom bindings:** deferred until in-game prompts can correctly reflect the selected bindings.

Community hardware testing is welcome; the project owner does not have the original console controllers for direct testing. No controller type is advertised as fully supported until tested.

### Optional future work

- **Alternative graphics backends:** Direct3D 11 first for investigation, with Vulkan, Direct3D 12 and optional legacy Direct3D 9 later. None is implemented; OpenGL remains the reference.
- **Remaining world/object pop-in:** investigate dynamic object visibility and streaming limits where useful.
- **Unified soundtrack across districts and custom music:** deferred; original playlist banks observed to be identical and track availability depends on saved preferences. District-specific restrictions are not established.
- **Modding/resource overrides:** investigate loose-file overrides with fallback to original packed resource loading; not implemented.
- **Additional AA methods:** optional research only; FXAA and SMAA are sufficient for the current milestone.

Photo mode and free camera are not planned. Preserve the original console feature set before introducing further enhancements. Priorities may change with testing; no fixed release date is promised.

## Performance

Owner hardware: Intel Core i5-12500H, RTX 4060 Laptop GPU and 64 GB RAM. Early gameplay throughput was approximately 40 FPS; later optimization reached near 60 FPS in lighter scenes.

The latest four-scale comparison used 1920 × 1080 output, VSync off, 16× AF, trilinear, FXAA, corrected motion blur and 2× scenery/traffic. Each sample covers approximately 77–84 seconds of selected post-initialization gameplay.

| EFB scale | Internal framebuffer | XFB copies/s | Changed presentations/s |
| --- | --- | ---: | ---: |
| 1× | 640 × 528 | 55.29 | 51.47 |
| 2× | 1280 × 1056 | 56.54 | 51.93 |
| 3× | 1920 × 1584 | 56.25 | 52.16 |
| 4× | 2560 × 2112 | 54.63 | 50.74 |

On this system, reducing resolution or raising the queue from one to two frames did not yield a clear throughput improvement. These are manually played samples, not deterministic replays. XFB copies and changed framebuffer generations are proxies, not independent measurements of display FPS. Approximately 60 swaps/s included repeated presentations.

The opt-in compact EFB readback transfers at most 76,800 bytes instead of 2,703,360 per initial snapshot (97.16% less), retaining the full GPU snapshot for exact fallback. At least 2,160 captures matched the original readback on the owner's NVIDIA system. In a separate verification-off gameplay run, mean readback wait fell from 2.342 to 2.025 ms; overall XFB throughput was essentially unchanged (56.22 vs 56.16/s), while frequent-readback intervals improved from 53.96 to 55.48/s. Different workloads prevent attributing a causal FPS gain. The fallback expansion is covered by local tests but was not exercised in owner gameplay.

The SMAA smoke test confirms correct activation and visible gameplay, not a controlled comparison of AA performance. Consistent 60 FPS, frame pacing and lower-end hardware support remain targets, not claims.

See [renderer profiling](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_RENDERER_PERF.md), [graphics research](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PC_GRAPHICS_RESEARCH.md) and [input research](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PC_INPUT.md) for measurements and verification limits.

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

SMAA uses the [MIT-licensed reference implementation](https://github.com/iryoku/smaa), with its upstream copyright and license retained.

Thanks to the [WiiKit](https://github.com/vs-sr-dev/wiikit), [NWiiRecomp](https://github.com/NWiiRecomp/NWiiRecomp) and [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) developers, the wider reverse-engineering community, and everyone testing the port.

*Roadmap updated December 6, 2026.*
