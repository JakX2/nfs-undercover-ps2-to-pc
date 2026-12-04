# Owner-local controls screen texture capture

This diagnostic identifies the textures used by the original controls
screen. It does not replace the artwork or modify any disc files.

Configure the existing optimized build with UC_RENDERER_PERF=ON and
UC_PC_TEX_CAPTURE=ON. Keep all other existing cache options. Rebuild
wiiboot. Launch with UC_PC_TEX_CAPTURE_DIR pointing to a private writable
directory outside the repository. Open Controls, wait for the screen
to settle, then press F9 once.

The renderer creates a new capture-N directory and reads base-level
RGBA8 textures referenced by its used_maps mask during up to three
subsequent XFB-copy frames (or three seconds, whichever comes first).
It skips EFB copies, missing textures and textures larger than 1024 in
either dimension. Deduplication is by renderer texture ID within the
capture, with up to 128 attempted IDs and 64 MiB RGBA data. These are
candidate textures, not a proof of visible coverage or exact FNG object
identity. A readback may temporarily stall rendering. The capture is
disabled unless explicitly built and launched with a destination and
triggered with F9. PNG writer is the existing upstream writer; the
finished log counts attempted images, not verified successful writes.

Keep captures private; no original artwork is to be committed. Compare
a normal pause-menu capture with the controls screen capture to isolate
the controller, lines, fonts and other UI resources. If F9 produces no
PNG files, collect the UC_TEX_CAPTURE log lines and confirm the build
option and destination. Use the existing original settings and preserve
the known-working binary before building.

Validation: four unique source anchors checked against pinned WiiKit
video.cpp at a60fb598e1e1482be8e674187b088bc5a81cd4f4; existing renderer
patches inspected for anchor overlap; upstream PNG declaration and GL
readback API verified. Windows compile, execution and captured texture
identity are pending. No new game assets or translated source committed.
