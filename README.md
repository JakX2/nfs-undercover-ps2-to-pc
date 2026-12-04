> **Windows Alpha 0.1 release candidate:** [Installation guide and release checklist](ALPHA_0.1.md). This branch preserves the owner-tested native Wii gameplay baseline; the clean installer is still being validated.

# Need for Speed: Undercover (Wii/PS2) → Native PC

**An experimental native Windows PC port of the console version of *Need for Speed: Undercover*, based on the original Wii game.**

> **Current status (December 4, 2026): Playable on Windows, in active development.**
> Original game menus, racing, free-roam driving, keyboard input and audio are working in owner testing. Race completion has been demonstrated, and the latest owner screenshot shows 59.9 FPS during free-roam driving. This is a private development build, not a finished public release.

![Status](https://img.shields.io/badge/status-playable%20development%20build-brightgreen) ![Platform](https://img.shields.io/badge/platform-Windows%20x64-blue) ![Architecture](https://img.shields.io/badge/architecture-Wii%20static%20recompilation-informational) ![Release](https://img.shields.io/badge/public%20release-not%20yet-lightgrey)

The goal is to preserve the distinctive Wii/PS2 game's world, handling, physics, AI, career and audiovisual presentation while bringing it to modern PCs. The project executes ahead-of-time (AOT) recompiled original game logic, rather than modifying the existing PC edition or requiring Dolphin or PCSX2.

## Current development

The active implementation uses [WiiKit](https://github.com/vs-sr-dev/wiikit), pinned to [a60fb59](https://github.com/vs-sr-dev/wiikit/commit/a60fb598e1e1482be8e674187b088bc5a81cd4f4), with Undercover-specific runtime integration and offline audio-bank recompilation.

- **Active branch:** [research/wiicompiled-undercover](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/wiicompiled-undercover)
- **Source and technical documentation:** [research/wiicompiled_undercover](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/wiicompiled-undercover/research/wiicompiled_undercover)
- **Windows developer setup:** [local build guide](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WINDOWS_LOCAL.md)
- **Reference race-completion build:** [5432cc3](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/5432cc3d303be72ef0cd7c265cdc4063d351cb50)
- **Latest renderer optimization milestone:** [a2de584](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/a2de58477242533477dcc26f25f1dc5a32063a5f)
- **PC modernization milestone:** [a2539dc](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/a2539dcf0698b87d7288079a55ccad9abb57902e) (early warning-screen skip; full Windows validation of this patch pending)

## Project status

| Area | Status |
| --- | --- |
| Native Windows x64 build | Compiles and links successfully |
| Original game startup and frontend | Working in owner testing |
| 3D world rendering and driving | Working in tested races and free roam |
| Race completion | Confirmed by the owner |
| Audio | Working in tested gameplay; DSP resampling uses a linear fallback |
| Keyboard controls | Experimental PC layout through Classic Controller support |
| Rendering | OpenGL backend; configurable internal resolution |
| Performance | Near 60 FPS in lighter gameplay; 59.9 FPS observed during free roam, with heavier scenes still requiring optimization |
| Career, saving and loading | Full progression and save persistence not yet verified |
| Free roam | Driving and world rendering demonstrated on Windows; extended testing pending |
| Police pursuits and customization | Broader compatibility testing pending |
| Local split-screen multiplayer | Not yet verified |
| PC startup settings and racing gamepad layout | Experimental INI and controller mapping implemented; full validation pending |
| Wii HOME menu and early warning screens | Optional PC-host HOME input filter and early warning skip implemented; full Windows validation pending |
| Widescreen, PC button artwork and visual enhancements | Planned |
| Public release | Not available |

The original executable contains approximately 28,000 translated functions and entry units. Successful racing does not establish that every translated instruction, hardware service, game mode or asset path is supported.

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
- **PC input:** an opt-in Classic Controller mode and configurable keyboard profile enabled race completion. Original Wii button prompts remain visible. See [PC input](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PC_INPUT.md).
- **Performance research:** exact texture snapshots, GPU-assisted EFB sampling, OpenGL state caching, GX parser/vertex-format caching, redundant GX record elimination and bulk FIFO writes have been implemented as incremental, optional optimizations. Owner gameplay measurements show improved throughput; individual changes still require controlled regression testing. See [GX records](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_GX_RECORDS.md).
- **PC modernization:** experimental INI-based host settings, a PC-style gamepad layout, HOME input filtering and an optional early strap-screen skip are implemented. The skip retains the original retrace guards and cleanup; the separate frontend warning sequence is unchanged. See [PC host settings](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PC_HOST.md) and [startup warnings](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_STARTUP_WARNINGS.md). These additions are not all verified in a complete Windows gameplay build.

## Performance

Owner testing on an Intel Core i5-12500H, RTX 4060 Laptop GPU and 64 GB RAM has progressed from roughly 40 FPS to near 60 FPS in lighter gameplay.

| Test or milestone | Reported / estimated FPS |
| --- | ---: |
| Initial gameplay, 1x (640 × 528) | 42.8 |
| Initial gameplay, 2x (1280 × 1056) | 40.2 |
| GX parser cache, 2x | 54.70 |
| GX records with diagnostic profiling disabled, 2x | 56.61 |
| Latest free-roam screenshot (December 4, 2026) | 59.9 (instantaneous counter) |

These are owner-reported observations and approximate averages from selected manually played sessions, not synchronized replay benchmarks. The latest screenshot does not establish its internal resolution, a sustained average, or minimum hardware requirements. WiiKit's counter tracks XFB-copy events rather than independently verified unique displayed frames. The 2x measurements indicate approximately 41% higher throughput than the initial 2x estimate, but differing scenes and profiling settings prevent attributing the entire improvement to individual patches.

Remaining priorities include texture-memory validation, GX/MMIO overhead, vertex decoding and EFB synchronization. Sustained 60 FPS across the entire game remains a target rather than a verified achievement.

Technical notes: [renderer profiling](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_RENDERER_PERF.md), [GX profiling](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_GX_PERF.md), [texture snapshots](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_GX_SNAPSHOTS.md), [EFB gather](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_EFB_GATHER.md), [OpenGL state](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_GL_STATE.md), [GX parser](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_GX_PARSER.md), [GX records](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_GX_RECORDS.md).

## Development roadmap

- Optimize the renderer, texture validation, framebuffer readbacks and translated CPU code.
- Validate and expand the experimental INI-based PC graphics settings, then provide an in-game settings interface.
- Investigate correct widescreen projection, HUD positioning, optional Speedbreaker blur removal and the visible rectangular screen-space overlay. Identify the overlay's origin before changing it.
- Validate the early warning skip and HOME input filter on Windows; investigate the separate frontend warning sequence without disrupting asynchronous loading.
- Replace Wii controller diagrams, button icons and console-specific instructions with PC equivalents; improve configurable keyboard and gamepad controls.
- Investigate adjustable world/vehicle draw distance, geometry LOD and streaming distance, retaining an original-quality preset.
- Expand gameplay validation to full career progression, saves, police pursuits, extended free roam, customization, repeated races and local split-screen.
- Prepare a reproducible owner-data build and eventual user-friendly launcher.

Visual enhancements and game-specific patches are planned unless explicitly identified above as implemented. Compatibility testing continues alongside performance work.

## Building and testing

The current build is intended for developers with their own matching Wii game data. It requires the supported symbol-rich ELF and DOL, extracted disc files, the pinned WiiKit source, and a Windows C++ toolchain (MSYS2 CLANG64, Python, CMake, Ninja and SDL3).

Follow the [Windows developer guide](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WINDOWS_LOCAL.md) and [offline audio compiler documentation](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_AEMS_OFFLINE.md). Use a separate build directory for experimental optimizations and preserve a known-working executable and save data. No prebuilt game executable or one-click installer is provided.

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

**There is a playable private development build, but no public installable release yet.**

## Credits

Thanks to the [WiiKit](https://github.com/vs-sr-dev/wiikit) developers and the wider console recompilation and reverse-engineering communities. Earlier research also benefited from [NWiiRecomp](https://github.com/NWiiRecomp/NWiiRecomp) and [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp). All original game rights remain with their respective owners.

Historical README before the December 4 update: [archived version in Git history](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/26e3daa0fea4236bb926ca85dafc09017ea699d3/README.md).
