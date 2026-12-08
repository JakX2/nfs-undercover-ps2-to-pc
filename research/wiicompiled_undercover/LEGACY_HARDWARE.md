# Legacy hardware compatibility

## NVIDIA GeForce GTX 460M (1.5 GB VRAM)

Owner-reported Windows gameplay test, December 8, 2026. The released offline installer was installed on a second laptop equipped with a GeForce GTX 460M, a 2010-era mobile GPU with 1.5 GB of dedicated VRAM. The game launched, rendered and was playable in races after lowering settings. No game rebuild was reported.

| Test | Configuration | Observed performance |
| --- | --- | --- |
| Initial | 1920×1080 output, 3× internal scale, enhancements disabled as reported | Low FPS; no numeric result recorded |
| Original preset | 1280×720 windowed, 1× internal scale (640×528), VSync on, brightness 100%, original HUD | About 7 FPS |
| Lowest settings | Manually reduced settings; exact final configuration not recorded | Around 35 FPS in an unspecified scene |
| Racing at lowest settings | Same low-settings test session | About 20–25 FPS initially; later described as playable at 20–30 FPS |

The tester considered 20–30 FPS playable. These are informal observations, not captured frame-time measurements, a deterministic benchmark, or a full compatibility qualification. CPU, system RAM, Windows version, GPU driver, exact final settings, race conditions and executable hash were not recorded. The improvement cannot be attributed to an individual setting without controlled tests. No claim is made about AVX2 availability on this machine, sustained frame pacing, or exact simulation speed.

## Suggested starting configuration for older hardware

Start from Original, set internal resolution to 1×, use a small output resolution such as 854×480 or 1280×720, disable anti-aliasing and motion blur, use original texture filtering and anisotropy, default vehicle detail, 1× scenery/traffic distance and one queued frame. Compare VSync off and on. These are suggested troubleshooting settings, not a reconstruction of the exact final test configuration. Change one option at a time when identifying bottlenecks.

## Interpretation

This is evidence that the Windows port can run on a second laptop with a much older NVIDIA GPU and only 1.5 GB VRAM. It is not a universal minimum GPU or VRAM requirement. The installer and gameplay worked on the second laptop, but a controlled disconnected clean-machine installation, extended stability, other GPU families and broader hardware testing remain outstanding.

For future tests record the CPU, RAM, Windows version, graphics driver, executable hash, all launcher settings, race/scene, FPS and ideally frame-time logs. See [Player guide](PLAYER_GUIDE.md) and [renderer profiling](WIIKIT_RENDERER_PERF.md).
