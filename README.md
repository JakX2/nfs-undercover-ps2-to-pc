# Need for Speed: Undercover (Wii/PS2) → Native PC

**An experimental native Windows PC port of the console version of *Need for Speed: Undercover*, based on the original Wii game made by Exient Entertainment.**

> **Current status (December 4, 2026): Playable development build on Windows.** The original game boots, renders its frontend and 3D racing world, accepts keyboard input, plays audio and has completed a race. This is an early development milestone, not a finished public release.

The goal is to preserve the distinctive Wii/PS2 game's world, handling, physics, AI, career and audiovisual presentation while bringing it to modern PCs. The project executes ahead-of-time (AOT) recompiled original game logic, rather than modifying the existing PC edition or requiring Dolphin or PCSX2.

## Current development

The active implementation uses [WiiKit](https://github.com/vs-sr-dev/wiikit), pinned to [a60fb59](https://github.com/vs-sr-dev/wiikit/commit/a60fb598e1e1482be8e674187b088bc5a81cd4f4), with Undercover-specific runtime integration and offline audio-bank recompilation.

- **Active branch:** [research/wiicompiled-undercover](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/wiicompiled-undercover)
- **Source and technical documentation:** [research/wiicompiled_undercover](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/wiicompiled-undercover/research/wiicompiled_undercover)
- **Windows developer setup:** [local build guide](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WINDOWS_LOCAL.md)
- **Reference race-completion build:** [5432cc3](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/5432cc3d303be72ef0cd7c265cdc4063d351cb50)
- **Current optimization experiment:** [26e3daa](https://github.com/JakX2/nfs-undercover-ps2-to-pc/commit/26e3daa0fea4236bb926ca85dafc09017ea699d3)

## Project status

| Area | Status |
| --- | --- |
| Native Windows x64 build | Compiles and links successfully |
| Original game startup and frontend | Working in owner testing |
| 3D world rendering and driving | Working in tested races |
| Race completion | Confirmed by the owner |
| Audio | Working in tested gameplay; DSP resampling uses a linear fallback |
| Keyboard controls | Experimental PC layout through Classic Controller support |
| Rendering | OpenGL backend; configurable internal resolution |
| Performance | Approximately 60 FPS in menus; typically 30–50 FPS during tested races |
| Career, saving and loading | Full progression and save persistence not yet verified |
| Police pursuits, free roam and customization | Broader compatibility testing pending |
| Local split-screen multiplayer | Not yet verified |
| PC-specific interface and graphics settings | Planned |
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
- **Performance research:** Windows profiling identified repeated texture-memory hashing and synchronous EFB readbacks as important costs. Optional shader lookup and GX fast-path changes are implemented. The new bounded exact texture snapshot experiment is awaiting Windows gameplay validation.

## Performance

Initial owner benchmarks on an RTX 4060 Laptop GPU with audio enabled and a warmed shader cache:

| Internal resolution | Estimated gameplay FPS |
| --- | ---: |
| 640 × 528 (1x) | 42.8 |
| 1280 × 1056 (2x) | 40.2 |

These are approximate averages selected from manually played sessions, not synchronized benchmarks or minimum hardware requirements. The small resolution-dependent difference suggests substantial non-pixel-processing overhead. Later GX profiling recorded approximately 286 GB of repeated memory hashing and 52.9 seconds of hashing time across an entire session.

The current priority is reducing this overhead and expensive framebuffer readbacks while retaining the original visuals. Stable 60 FPS is a target, not a verified achievement.

Technical notes: [renderer profiling](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_RENDERER_PERF.md), [GX profiling](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_GX_PERF.md), [texture snapshot experiment](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_GX_SNAPSHOTS.md).

## Development roadmap

- Optimize the renderer, texture validation, framebuffer readbacks and translated CPU code.
- Expose persistent PC graphics settings: resolution, display mode, internal resolution and aspect ratio.
- Investigate correct widescreen projection and optional Speedbreaker blur removal, using the PS2 patches as references rather than applying their addresses to Wii code.
- Replace Wii controller diagrams, button icons and console-specific instructions with PC equivalents; improve configurable keyboard and gamepad controls.
- Investigate adjustable world/vehicle draw distance, geometry LOD and streaming distance, retaining an original-quality preset.
- Validate career progression, saves, police pursuits, free roam, customization, repeated races and local split-screen.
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

Historical README before the December 4 update: [archived version in Git history](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/9bcd03208fa4e538220eae65b8f80cbff7ca5dab/README.md).
