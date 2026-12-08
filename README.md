# Need for Speed: Undercover — Native PC Port

**An unofficial, playable Windows PC port of the Wii edition of Need for Speed: Undercover, originally developed by Exient Entertainment.**

![Status](https://img.shields.io/badge/status-playable-brightgreen) ![Platform](https://img.shields.io/badge/platform-Windows%20x64-blue) ![Architecture](https://img.shields.io/badge/architecture-Wii%20static%20recompilation-informational)

[Player guide](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/PLAYER_GUIDE.md) · [Downloads](https://github.com/JakX2/nfs-undercover-ps2-to-pc/releases) · [Report a bug](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues) · [Development source](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/wiicompiled-undercover/research/wiicompiled_undercover/)

The original Wii game runs on Windows through ahead-of-time static recompilation. This is not a mod of the original PC release and does not require Dolphin or PCSX2. Our goal is to preserve the console edition's distinctive world, physics, handling, AI, career and audiovisual presentation, while adding practical PC features.

**Current status:** playable in owner testing, with a working offline installer and two-player local split-screen gameplay. Full game completion and broad hardware compatibility have not yet been established. The project is not assigned a new version number or a completion percentage.

## Downloads and installation

The newly tested offline installer packages an already-built native runtime and a disc importer. It has been successfully installed and played by the project owner. The project owner reports that the offline installer has now been published after reviewing distribution rights. See [GitHub Releases](https://github.com/JakX2/nfs-undercover-ps2-to-pc/releases) for the download.

The [earlier public local-build installer](https://github.com/JakX2/nfs-undercover-ps2-to-pc/releases/tag/v0.1.0-prealpha.1) remains available and requires an internet connection to obtain build dependencies. Its [installation instructions](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/release/alpha-0.1/ALPHA_0.1.md) are separate. It does not contain all the current development features.

For the offline package, supply your own matching North American Wii disc (RX9E69) in ISO, RVZ or WBFS format, or an extracted DATA directory. Setup installs the runtime; the importer validates and extracts/copies your original data. Open Undercover Settings to configure the game, then select Play. The launcher handles the runtime arguments and optimization flags. See the [complete player guide](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/PLAYER_GUIDE.md) for requirements, controls, troubleshooting and save backups.

### System requirements

- Windows 10/11 x64, Windows PowerShell 5.1 and an OpenGL 4.5-capable graphics driver.
- A legally obtained, matching RX9E69 Wii game image or extracted game data.
- Keyboard or compatible SDL gamepad; enough disk space for runtime, extracted data and temporary import files.

Minimum CPU, GPU and RAM requirements are not established. Owner tests include an Intel Core i5-12500H / RTX 4060 Laptop GPU / 64 GB RAM system and a second laptop with a GeForce GTX 460M (1.5 GB VRAM), which achieved playable racing at reduced settings. These are tested configurations, not minimum specifications.

## Features and current status

| Feature | Status |
| --- | --- |
| Native Windows x64 startup and original frontend | Owner-tested |
| Single-player racing, free roam and race completion | Owner-tested |
| Original audio and soundtrack | Working in tested gameplay |
| Local two-player split-screen | Car selection and in-race gameplay verified with keyboard and a physical controller; Player 2 bindings/prompts need work |
| Offline installer and disc import | Corrected package installed and played on two Windows laptops; controlled offline clean-machine test pending |
| PC configuration launcher | General, Graphics, Controls and Advanced tabs; Play and Settings shortcuts |
| Internal resolution | Auto or 1×–4× original EFB resolution |
| Output resolution and fullscreen | Window choices through 3840×2160, widescreen, desktop-borderless fullscreen, VSync and frame queue options; wider hardware testing pending |
| Graphics presets | Original, Performance, Recommended, High Quality and Custom |
| Image quality | Optional FXAA/SMAA, up to 16× AF, trilinear filtering and brightness control |
| World rendering | Scenery distance up to 2×, traffic spawn radius up to 2×, optional higher vehicle detail |
| Presentation | Widescreen HUD options, motion blur, vignette and Speedbreaker tint toggles |
| PC controls | Arrow/WASD keyboard profiles; Xbox, PlayStation and Classic control schemes via SDL/Classic bridge; gamepad prompts and model coverage remain limited |
| Console-specific UI cleanup | Early wrist-strap screen skipped by default; identified frontend missing-string overlays fixed and verified in current installed build |
| Optional extras | Wii/PS2-style Porsche 911 GT2 livery selection (matching local artwork required), debug customization |
| Runtime optimizations | Exact texture snapshots/AVX2 comparison, GX parser/record and FIFO improvements, OpenGL state cache, compact EFB readback, VI commit synchronization and SMAA reuse; LTO/PGO build path |

### Local multiplayer

Original two-player couch multiplayer is functional in the tested setup. The owner reached car selection and a split-screen race using keyboard and controller. Both views, cars, HUDs and the shared minimap rendered successfully.

Player 2 may retain original Wii controller bindings even when a PC gamepad is used. Button prompts can show keyboard or Classic Controller symbols instead of the physical controller. Full race completion in multiplayer, rematches, controller permutations and performance have not yet been comprehensively tested. Online/LAN multiplayer is not implemented.

### Recommended graphics settings

| Preset | Internal scale | Filtering | Anti-aliasing | Scenery / traffic | Vehicle detail |
| --- | --- | --- | --- | --- | --- |
| Original | 1× | Original | Off | 1× / 1× | Default |
| Performance | 2× | 4× AF, trilinear | Off | 1× / 1× | Default |
| Recommended | 3× | 16× AF, trilinear | SMAA | 2× / 2× | Default |
| High Quality | 3× | 16× AF, trilinear | SMAA | 2× / 2× | High Quality |

The default is Recommended, VSync on, one queued frame and vignette off. Output resolution is independent of internal scale. Try Performance or Original if the game struggles. All fixed presets retain motion blur; individual settings are configurable.

## Performance

Earlier owner tests improved from roughly 40 FPS to near 60 FPS in selected gameplay. The optimized PGO/AVX2 build reached approximately 59.94 changed framebuffer presentations per second in a manually played sample at 3× EFB, 16× AF, trilinear filtering, SMAA, 2× scenery/traffic and default vehicle detail. Changed framebuffer generations are a proxy, not a direct measurement of physical display refreshes. The latest overlay-corrected executable remains playable, but its performance has not been measured in a controlled comparison with the earlier build.

Do not treat these results as guaranteed 60 FPS, a minimum system requirement, or split-screen performance data. CPU/runtime work, GPU readback, streaming and frame pacing can all influence the result. See the [renderer profiling notes](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_RENDERER_PERF.md) and [AVX2 research](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_GX_EXACT_AVX2.md).

### Legacy hardware test (December 8, 2026)

The same released installer was successfully used on a second Windows laptop with an NVIDIA GeForce GTX 460M (1.5 GB VRAM).

| Configuration | Reported FPS |
| --- | ---: |
| Original preset, 720p output, 1× internal resolution, VSync on | ~7 |
| Lowest settings, unspecified scene | ~35 |
| Lowest settings, racing | ~20–30 |

The owner considered racing playable at 20–30 FPS. These are informal observations, not controlled benchmark results. The exact final settings, CPU, RAM and driver were not recorded. This demonstrates legacy GPU compatibility in one tested configuration, not a formal minimum requirement. See the [legacy hardware test notes](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/LEGACY_HARDWARE.md).

## Known limitations and future work

- Full career progression, save/load across all modes, pursuits, all cars/events and long-session stability require more coverage.
- Local multiplayer has working gameplay, but per-player bindings and prompts are incomplete. Online play is not supported.
- Lower-end CPUs and GPUs, other GPU drivers, controller models, hotplug and vibration require further testing.
- Additional localization, rendering and audio edge cases may remain. Original Wii network services are not available.
- Clean-PC offline installation, upgrade/uninstall preservation and distribution licensing need further validation.
- OpenGL is the implemented renderer. Direct3D, Vulkan and Android are possible future research, not supported platforms or promised features.

The project has no fixed completion percentage or release schedule. Community testing and independently authored contributions are welcome.

## Architecture and development

The active implementation uses [WiiKit](https://github.com/vs-sr-dev/wiikit), pinned to [a60fb59](https://github.com/vs-sr-dev/wiikit/commit/a60fb598e1e1482be8e674187b088bc5a81cd4f4), with Undercover-specific runtime integration and an offline AEMS audio-bank compiler. Original Wii PowerPC functions execute as compiled host code, with console OS, memory, GX graphics, input and DSP/audio behavior supplied by the runtime. This is a static recompilation-based port, not a complete reconstruction of the original source code.

- [Windows developer build guide](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WINDOWS_LOCAL.md)
- [Offline installer builder](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_OFFLINE_INSTALLER.md)
- [Native core-link baseline](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_CORE_LINK_BASELINE.md)
- [Playable baseline](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PLAYABLE_BASELINE.md)
- [Offline AEMS audio compiler](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_AEMS_OFFLINE.md)
- [PC input research](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PC_INPUT.md)
- [PC graphics research](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/WIIKIT_PC_GRAPHICS_RESEARCH.md)
- [Earlier detailed technical README](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/f22e220ba2a74cf80251dd5e4526f033b4c54eb2/README.md)

Development builds require owner-supplied original game data and a Windows toolchain. Preserve a known-working executable, the matching symbols and save data before experiments. Synthetic tests, native link tests and owner gameplay are different levels of validation.

Earlier [NWiiRecomp research](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/wii-native-recomp-preflight), [PS2 native recompilation experiments](https://github.com/JakX2/nfs-undercover-ps2-to-pc/tree/research/undercover-ps2-elf-call-index) and [Carbon resource research](https://github.com/JakX2/nfs-undercover-ps2-to-pc/pull/33) remain available for historical reference. The active playable port is Wii-based, not a PS2 or Carbon PC conversion.

## Bug reports

Include the Windows version, CPU/GPU/driver, RAM, input device, game disc ID, installer/executable SHA-256 or source commit if available, graphics settings, reproduction steps and sanitized console excerpts. See the [player guide](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/research/wiicompiled-undercover/research/wiicompiled_undercover/PLAYER_GUIDE.md) for common issues. Do not upload proprietary game data, generated source or game-derived executables.

## Rights and credits

This is an unofficial fan research project, not affiliated with Electronic Arts, Nintendo or the original developers. All original game rights remain with their respective owners. The public source repository contains independently authored tools, runtime integration, tests and documentation; users supply their own legally obtained game data. The offline package contains game-derived native code; the project owner reports having reviewed distribution rights before publication. This does not grant blanket permission to redistribute the game or its assets. The original disc data must still be supplied by the player. No new project-wide license is granted by this README.

SMAA uses the [MIT-licensed reference implementation](https://github.com/iryoku/smaa), with copyright and license retained. Thanks to the [WiiKit](https://github.com/vs-sr-dev/wiikit), [NWiiRecomp](https://github.com/NWiiRecomp/NWiiRecomp) and [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp) developers, the wider reverse-engineering community and everyone testing the port.

*Status updated December 8, 2026.*
