# Native-grid EFB readback experiment

Owner Windows snapshot run at 2x (26e3daa): 25582 GX frames, 13026
presents, 8433 uploads, 2053 readbacks, zero shader links. Normal shutdown
statistics. Compare and save 20.894306 seconds combined, remaining palette
hash 0.094224 seconds; all other measured hash categories zero.
Using a common post-AX-restart renderer >=5 ms/frame selection, previous
fastpath 39.470 FPS / 8.127 ms texture work, snapshots 50.716 FPS /
2.919 ms texture work (116 intervals). Manually driven sessions, not
matched benchmarks. The prior 39.865 FPS estimate used texture >=4 ms;
that threshold is no longer suitable after the optimization.
Snapshot run: frequent readbacks 44.089 FPS (44 intervals), no readbacks
54.980 FPS (66 intervals); 4.726 ms mean readback. No visual correctness
claim from log alone.

EFB gather: opt-in CMake UC_EFB_GATHER=ON requires UC_RENDERER_PERF=ON.
At runtime UC_EFB_GATHER=1 activates it for scales above one. The compute
shader reads the original color and float depth texels at native
coordinates multiplied by scale, packs ARGB and depth float bits into
an SSBO, then downloads the native grid. Original CPU depth quantization
retained. At 2x this transfers 2703360 bytes instead of 10813440.
No change to the original GX queue, synchronization contract or copy
readback path. GL errors or unavailable compute support fall back.
UC_EFB_VERIFY=1 additionally runs the original full readback, compares
all outputs, uses reference output and disables gather after mismatch.
Verification mode is not suitable for FPS measurements.

Validation: generated renderer object compiled locally with Clang 17.
An EGL surfaceless Mesa 25.0.7 llvmpipe OpenGL 4.5 test compiled the
actual compute shader and compared randomized RGBA8 and D32F textures
with glReadPixels at scales 2, 3 and 4. All 337920 samples per channel
per scale matched (ARGB and float depth bits). This exercises the shader,
not the complete game/renderer integration. Windows GPU and actual
performance are not yet verified.

Keep snapshots enabled. First run gather plus verify and check
UC_EFB_VERIFY matched= markers, with no mismatch or GL errors. Then
unset UC_EFB_VERIFY and repeat for performance. Unset UC_EFB_GATHER
to restore the original readback without rebuilding.
