# Need for Speed: Undercover PC — Player guide

This guide describes the owner-tested native Wii-to-Windows build and its offline installer. The port is playable, but its overall completeness is not yet established. No numbered release or completion percentage is assigned here.

## Requirements

- Windows 10 or 11, x64, Windows PowerShell 5.1 and a graphics driver supporting OpenGL 4.5.
- A legally obtained North American Wii copy of Need for Speed: Undercover (disc ID RX9E69), matching the supported executable and file layout.
- Enough disk space for the installed runtime and extracted game data. Import needs additional temporary space. Minimum CPU, GPU and RAM requirements have not been established.
- Keyboard or compatible SDL gamepad. Individual models and adapters have not been comprehensively tested.

Owner test systems include an Intel Core i5-12500H, NVIDIA GeForce RTX 4060 Laptop GPU, 64 GB RAM laptop and a second laptop with an NVIDIA GeForce GTX 460M (1.5 GB VRAM). The latter ran races at approximately 20–30 FPS on lowest settings, described by the tester as playable. These are tested configurations, not minimum requirements. See [legacy hardware test notes](LEGACY_HARDWARE.md) for the recorded observations and suggested low-end settings.

## Installation

The offline installer packages an already-built native runtime and an importer. It does not require the player to install a compiler, MSYS2, Python, Git, CMake or Dolphin, and does not download the original game. This package has been built and installed successfully by the project owner. The project owner reports having published the package after reviewing distribution rights; see [GitHub Releases](https://github.com/JakX2/nfs-undercover-ps2-to-pc/releases). The earlier public installer instead builds the game locally from your own data; follow its separate instructions if using that download.

1. Obtain the installer from an authorized source, and check its SHA-256 against the publisher's manifest where provided. The current offline setup is unsigned; do not bypass security detections.
2. Run the setup and choose a writable directory. The default is under Local AppData; a desktop directory with spaces also worked in owner tests.
3. Choose Import game data when prompted (or run Import Game Data.cmd later). Select Yes for a matching ISO, RVZ or WBFS image, or No for an existing extracted DATA folder containing sys, files, ticket.bin and tmd.bin.
4. Allow the importer to finish. It verifies the original executable, disc identity and file layout. Existing disc data is validated rather than overwritten.
5. Open Undercover Settings, choose a graphics preset and keyboard/control scheme, and click Play. Subsequent launches can use Play Undercover.

Do not run build-integrated/nfs.exe directly: the launcher supplies configuration, resource paths, controller settings and runtime optimization flags.

## Graphics and display

The launcher has General, Graphics, Controls and Advanced tabs. Output resolution and Wii internal EFB rendering scale are separate.

| Preset | EFB scale | Filtering | AA | Scenery / traffic | Vehicle detail |
| --- | --- | --- | --- | --- | --- |
| Original | 1× | Original | Off | 1× / 1× | Default |
| Performance | 2× | 4× AF, trilinear | Off | 1× / 1× | Default |
| Recommended | 3× | 16× AF, trilinear | SMAA | 2× / 2× | Default |
| High Quality | 3× | 16× AF, trilinear | SMAA | 2× / 2× | High Quality |
| Custom | User selection | User selection | User selection | User selection | User selection |

All four fixed presets enable motion blur. Presets do not change output resolution, controls or frame timing. Start with Recommended on capable hardware; try Performance or Original if the game struggles. VSync on and one queued frame are the current default timing choices. More queued frames have not reliably improved throughput in owner testing.

Internal scale choices are Auto and 1×–4×. Window sizes range from 854×480 to 3840×2160; F11 toggles fullscreen. Brightness, FXAA/SMAA, HUD placement, motion blur, vignette and Speedbreaker tint can be adjusted separately. Vignette is off by default to avoid a widescreen menu overlay issue. Increased scenery/traffic distance and vehicle detail have additional performance costs and do not remove all streaming limits. The PS2-style red/black Porsche livery requires the optional matching local artwork; the game itself is the Wii version.

## Controls

Select Keyboard (Arrows or WASD) in the Controls tab for keyboard play. The launcher also exposes Xbox, PlayStation and Wii Classic control schemes; they use the Classic Controller bridge and their on-screen prompts may not match the physical device. These are not guarantees of every gamepad model or feature.

| Action | Arrows layout | WASD layout |
| --- | --- | --- |
| Accelerate | Up | W |
| Brake / reverse | Down | S |
| Steer | Left / Right | A / D |
| Accept | Enter | Enter |
| Back | Backspace | Backspace |
| Pause | Escape or Tab | Escape or Tab |
| Engage event (original D-pad Up) | W | Up |
| Change camera (original D-pad Left) | C or A | C or Left |
| Pursuit action (original D-pad Down) | S | Down |
| Camera stick | I/J/K/L | I/J/K/L |

The remaining original Classic actions use X or Alt, Space, G or Right Ctrl, and R as specified in the shipped key profiles. See the in-game controls screen for context-dependent actions. Custom binding editing and per-player prompt artwork are not fully supported.

### Local multiplayer

Two-player couch multiplayer has been tested by the owner using keyboard and a physical controller. The car selection screen and a split-screen race with separate cars, cameras, HUDs and a shared minimap were reached successfully.

Connect the controller before launching, leave the keyboard scheme selected for mixed input, then enter Multiplayer and select cars. Player 2 may retain original Wii controller bindings rather than the PC racing layout, and keyboard prompts can appear for both players. The exact second-player mapping, controller model coverage, full race completion, rematches and performance are not yet qualified. Online/LAN multiplayer is not implemented or advertised.

## Compatibility and troubleshooting

| Symptom | What to check |
| --- | --- |
| Import fails | Confirm the supported RX9E69 Wii image/extracted DATA directory; keep the exact importer error. PS2, PC and other Wii regions are not qualified. |
| Game fails to start | Launch via Undercover Settings or Play Undercover, verify game data, update the graphics driver if needed, and collect the console error. Do not copy random DLLs from the internet. |
| Low FPS or stutter | Try Performance/Original, 1× internal scale, lower output resolution, AA and motion blur off, original filtering and 1× scenery/traffic. Compare VSync off and on, keeping one queued frame. These are suggested settings, not the exact recorded GTX 460M configuration. Lower output resolution alone may not resolve CPU/runtime bottlenecks. |
| Wii wrist-strap screen returns | Close the game and check that skip_wii_warnings = on in undercover_pc.ini. New installations default to on; older saved INIs are preserved on upgrade. |
| MISSING STRING at top-right | The current tested native build suppresses two exact frontend fallback identities. Confirm you have the corrected executable and launch through the settings wrapper. Report other text problems rather than globally hiding strings. |
| Wii controller prompts | Expected with current gamepad profiles, especially Player 2; mapping and prompt work remains. |
| WiiConnect24 device errors | These appeared in successful owner runs because those network services are unavailable; they alone do not indicate a failed boot. |
| Missing boot ROM fonts or DSP coefficient file | Owner gameplay ran without these optional files; the runtime reported linear resampling. Full audio/font parity has not been established. |

## Saves, upgrades and removal

Back up nand-integrated (guest saves/system state), undercover_pc.ini and imported disc data before upgrades or troubleshooting. The installer is designed to preserve existing settings, NAND and imported data; complete upgrade/uninstall preservation and a separate clean-PC test remain outstanding. Never delete the development build or the known-working executable to fix an installed copy.

## Reporting problems

Include Windows version, CPU/GPU and driver, RAM, input device, disc ID/image format, launcher preset, internal/output resolution, exact reproduction steps and sanitized console excerpts. If possible identify the executable by its SHA-256 or source commit rather than a guessed version number. Do not post proprietary game data, compiled game-derived code, symbols, private paths or personal data.

## Scope of verification

Owner testing confirms Windows startup, frontend, driving, race completion in single player, audio, keyboard input, the corrected offline installer, warning-screen skip, overlay fixes, a short local multiplayer race, and installation and playable racing on a second laptop with GTX 460M (1.5 GB VRAM). Full career completion, save persistence across all modes, all controller types, broad GPU/CPU support, clean-machine installation and consistent frame pacing remain open. No completion percentage or final-release certification is implied.

See [developer setup](WINDOWS_LOCAL.md), [offline packaging](WIIKIT_OFFLINE_INSTALLER.md), [PC input research](WIIKIT_PC_INPUT.md) and [renderer profiling](WIIKIT_RENDERER_PERF.md).
