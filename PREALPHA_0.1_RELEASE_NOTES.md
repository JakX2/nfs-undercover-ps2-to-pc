# Need for Speed: Undercover PC – Alpha 0.1 public test

**Pre-alpha testing build. Not a finished release.**

An experimental native Windows x64 port of the Wii version of Need for Speed: Undercover, using ahead-of-time PowerPC recompilation through WiiKit. This is an unofficial fan project, not affiliated with Electronic Arts or Nintendo.

## Install

1. Download `Undercover-PC-Setup.exe` and `SHA256SUMS.txt` from Assets.
2. Verify the executable's SHA-256 using Windows PowerShell: `Get-FileHash .\Undercover-PC-Setup.exe -Algorithm SHA256`.
3. Run the setup wizard and select your own matching NTSC-U Wii image (RX9E69; ISO, WBFS or RVZ).
4. Select a new empty local installation directory with a short ASCII path without spaces, such as `C:\UC-alpha-gui`. Keep the original image outside it.
5. Select 4 parallel build jobs (more if your PC has sufficient RAM), then Install. The wizard downloads the official MSYS2 installer, compiler packages and pinned source, extracts the original image, compiles the game locally, installs the launcher and stages runtime dependencies.
6. Launch using the desktop shortcut or `Play Undercover.cmd`.

No precompiled game executable, original game files, or disc image is included. You supply your own compatible image. An internet connection and adequate disk space for the toolchain, extracted image and build outputs are required. Compilation can be resource-intensive; close other MSYS2 sessions first.

## Included

- Native WiiKit-based Windows build, PC launcher, resolution and aspect settings.
- Keyboard controls, arrows/WASD presets and replacement prompt artwork.
- Renderer and GX optimizations; motion blur, Speedbreaker tint and HUD options.
- Automatic original-image extraction, identity checks and local compilation.

## Validation and known limitations

- Project owner reports successful GUI installation and gameplay on the development PC.
- Windows CI: 15/15 synthetic tests, PowerShell syntax checks and installer compilation passed. This does not constitute a clean-PC game boot or hardware compatibility test.
- Only the supported matching RX9E69 revision is accepted. Other revisions, formats and configurations are not qualified.
- Save/load, additional hardware configurations and clean-PC installs need broader testing.
- Installer is unsigned. A Google Drive flag was reported for an installer copy; the exact detection and cause have not been independently established. The binary here is the unchanged CI artifact, not a modified or repacked copy intended to evade detection. If your security software reports a threat, do not bypass it; stop and report the exact detection.
- The MSYS2 package repository is rolling; not every compiler package version is frozen. There is no resume, cancellation or uninstall wizard yet.
- This test distribution does not grant rights to the original game or introduce a new project-wide open-source license. Upstream components retain their own licenses.

## Report problems

Open an issue with Windows version, CPU/GPU, image format and disc ID, failure stage, exact error text, and relevant sanitized log excerpts. Installation logs are local in `setup-logs` and `build-work`. Do not upload game images, original assets, generated game code, binaries, or personal paths.

[Issue tracker](https://github.com/JakX2/nfs-undercover-ps2-to-pc/issues)
[Installer build and test logs](https://github.com/JakX2/nfs-undercover-ps2-to-pc/actions/runs/47467145726)
[Installation documentation](https://github.com/JakX2/nfs-undercover-ps2-to-pc/blob/release/alpha-0.1/ALPHA_0.1.md)

Installer SHA-256: `bbf6fd311bfc6f1a09959b4a27a61fc095d34fb0fd6ae7358908d534377fdd63`

Source revision: `ffe7b032a0a925ee6a801d299977e96030f5fddc`. Installer backend pin: `7acd82524c86eb6c621022aab2cc721fb749e2fd`.
