# Need for Speed: Undercover (Wii/PS2) → Native PC

**An experimental native Windows PC port of the console version of *Need for Speed: Undercover*, based on the original Wii game.**

> **Current status (December 6, 2026): Playable native Windows port in active development.** Original menus, races, free roam, keyboard and audio work in owner testing. The existing public Alpha 0.1 installer is available; this branch contains newer, unreleased changes.

![Status](https://img.shields.io/badge/status-playable%20development%20build-brightgreen) ![Platform](https://img.shields.io/badge/platform-Windows%20x64-blue) ![Architecture](https://img.shields.io/badge/architecture-Wii%20static%20recompilation-informational) ![Release](https://img.shields.io/badge/release-0.1%20pre--alpha-orange)

[Public Alpha 0.1 download](https://github.com/JakX2/nfs-undercover-ps2-to-pc/releases/tag/v0.1.0-prealpha.1) · [Public README and installation instructions](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/main/README.md) · [Report a bug](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues)

The goal is to preserve the distinctive Wii/PS2 game's world, handling, physics, AI, career and audiovisual presentation while bringing it to modern PCs. The project executes ahead-of-time (AOT) recompiled original game logic, rather than modifying the existing PC edition or requiring Dolphin or PCSX2.

## Current development

The active implementation uses [WiiKit](https://github.com/vs-sr-dev/wiikit), pinned to [a60fb59](https://github.com/vs-sr-dev/wiikit/commit/a60fb598e1e1482be8e674187b088bc5a81cd4f4), with Undercover-specific runtime integration and offline audio-bank recompilation.

- [Active development branch](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/wiicompiled-undercover)
- [Source and technical documentation](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/wiicompiled-undercover/research/wiicompiled_undercover)
- [Windows developer setup](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WINDOWS_LOCAL.md)
- [Reference race-completion build](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/5432cc3d303be72ef0cd7c265cdc4063d351cb50)
- [Stable release branch](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/release/alpha-0.1)

## How it works

```text
Owner-provided Wii executable (ELF/DOL) and extracted disc files
                       |
                       v
           Verified inputs + WiiKit AOT translator
                       |
                       v
                Native C++ game code
                       |
            +----------+----------+
            |                     |
     Wii-compatible runtime     Offline AEMS callback compiler
     CPU state / memory          Original sound-bank archives
     OS / filesystem             Native audio callback code
     GX / DSP / input            |
            |                    |
            +----------+---------+
                       v
              Native Windows x64 executable
               OpenGL / SDL3 / host audio
```

Original game functions execute as compiled host code. Wii-specific operating-system and hardware behavior is provided by runtime implementations, including GX graphics and audio services. This is a static recompilation-based port, not a complete source-code reconstruction or a claim that every console subsystem has been replaced with a native PC equivalent.

### Recent milestones

- **Native translation and linking:** 27,944 translated units, 27,986 dispatch entries and 1,413,006 original instructions reported by the Windows build pipeline. Remaining translation gaps are documented separately in the [core-link baseline](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_CORE_LINK_BASELINE.md).
- **Frontend and racing:** original game rendering, input, world loading and driving reached on Windows.
- **Audio:** DSP AX restart handling and validated, relocated audio callbacks enabled in-race sound. The offline compiler discovered 352 banks, 464 callback entries and 73 unique code bodies from the original archives. The owner successfully built and played using this offline library, without the earlier manual capture-and-rebuild cycle. See [offline AEMS](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_AEMS_OFFLINE.md) and [playable baseline](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PLAYABLE_BASELINE.md).
- **PC input:** an opt-in Classic Controller mode and configurable keyboard profile enabled race completion. The original Classic mapping remains the basis of the keyboard profiles; later owner-tested fixed keyboard artwork and the explicit device selector are described below. See [PC input](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PC_INPUT.md).
- **Performance research:** exact texture snapshots, GPU-assisted EFB sampling, OpenGL state caching, GX parser/vertex-format caching, redundant GX record elimination and bulk FIFO writes have been implemented as incremental, optional optimizations. Owner gameplay measurements show improved throughput; individual changes still require controlled regression testing. See [GX records](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_GX_RECORDS.md).
- **PC modernization:** experimental INI-based host settings, a PC-style gamepad layout, HOME input filtering and an optional early strap-screen skip are implemented. The skip retains the original retrace guards and cleanup; the separate frontend warning sequence is unchanged. See [PC host settings](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PC_HOST.md) and [startup warnings](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_STARTUP_WARNINGS.md). These additions are not all verified in a complete Windows gameplay build.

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

## Building and testing

The current build is intended for developers with their own matching Wii game data. It requires the supported symbol-rich ELF and DOL, extracted disc files, the pinned WiiKit source, and a Windows C++ toolchain (MSYS2 CLANG64, Python, CMake, Ninja and SDL3).

Follow the [Windows developer guide](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WINDOWS_LOCAL.md) and [offline audio compiler documentation](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_AEMS_OFFLINE.md). Use a separate build directory for experimental optimizations and preserve a known-working executable and save data. The public Alpha 0.1 installer builds the game locally from owner-supplied data; development revisions are not included in that release.

Source-only synthetic tests and owner-private original-game execution are distinct types of validation. Passing a unit test or compiling a runtime object does not establish gameplay compatibility.

## Earlier research

The project investigated several approaches before reaching the current playable WiiKit build:

| Approach | Role |
| --- | --- |
| [NWiiRecomp native runtime](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/wii-native-recomp-preflight) | Earlier full-image translation, Wii OS and hardware initialization research; bounded original startup tests, not the current playable runtime. [Draft PR #36](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/36). |
| [PS2 native recompilation research](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/undercover-ps2-elf-call-index) | Alternative PS2 executable analysis and experiments using [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp). Retained as a separate research path. |
| [Carbon PC resource bridge](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/33) | Earlier geometry, texture and world-stream format research; not the architecture of the current native port. |

The WiiKit route is the active development priority. Earlier research remains available in its branches and Git history.

## Downloads, rights and distribution

This is an unofficial research project, not affiliated with Electronic Arts, Nintendo or the original developers.

The repository does not distribute original game executables, extracted assets, proprietary instruction dumps, generated game-derived C++ or compiled game binaries. Owners must supply their own legally obtained game data. Public contributions should contain independently authored source code, tests, tools and non-proprietary documentation.

**The public Alpha 0.1 installer is available.** New development features remain separate from that release until qualified.

## Credits

SMAA uses the [MIT-licensed reference implementation](https://github.com/iryoku/smaa), with upstream copyright and license retained.

Thanks to the [WiiKit](https://github.com/vs-sr-dev/wiikit) developers and the wider console recompilation and reverse-engineering communities. Earlier research also benefited from [NWiiRecomp](https://github.com/NWiiRecomp/NWiiRecomp) and [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp). All original game rights remain with their respective owners.

Historical README before the December 4 update: [archived version in Git history](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/26e3daa0fea4236bb926ca85dafc09017ea699d3/README.md).

*Roadmap updated December 6, 2026.*
