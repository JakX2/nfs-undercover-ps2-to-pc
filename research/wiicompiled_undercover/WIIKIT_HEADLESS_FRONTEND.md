# Undercover original main and frontend loading: native WiiKit headless baseline

December 4, 2026. WiiKit pin a60fb598e1e1482be8e674187b088bc5a81cd4f4.
The previously verified 27,986-entry original native core link is reused.
No generated game source, compiled guest code, original assets or raw logs
are committed.

## Original continuous execution

A Linux x86-64 headless runtime links upstream core, memory, OS/scheduler,
IOS, hardware, GX parser, AX mixer, WPAD and disc services. Only host
video/audio output and host input are disabled. The host rejects attempts
to enable video or audio. The private strict disc patch rejects missing,
short or failed reads of FST-declared resource regions. It does not invent
contents or pretend to provide a renderer. The patch is confined to a
SHA-pinned source copy; no upstream checkout is overwritten.

The matching original disc SYS files and ticket/TMD/region are present.
All 13 owner split ZIP volumes were retrieved through the connected Drive
account (streaming file references). All five STORE entries were recovered
by their central-directory disk/offset and verified against their recorded
CRC32 and original FST sizes. Original payload bytes were kept private.
CRC checks demonstrate archive consistency, not independent retail
asset authentication.

Actual original startup reached the SDK OS, DVD, VI, PAD, GX, AI, AX, DSP,
HID and Logitech initialization. An entry-only diagnostic print inserted
privately into the translated main function confirmed it was reached by
the original __start path. With incomplete data the strict runtime stopped
at ZDIR.BIN, then ZZDATA0.BIN, then ZZDATA1.BIN. All five containers were
then restored.

## Fixed real guest ABI mismatch

Original execution crashed on guest address 4 in IOModule::PollDevices.
The virtual GameDevice::PollDevice call changed nonvolatile r30 from the
valid object pointer to zero. Private stack-slot checkpoints identified
KPADRead as the first overwrite. The translated original KPADiRead and
GameDevice sample array independently establish a 0xB0-byte KPADStatus
stride. The upstream HLE defaults to 0xF0; its clear loop therefore
overran the actual 176-byte caller buffer by 64 bytes, destroying saved
registers. This is not a missing pointer or an unsupported CPU opcode.

undercover_layer.cpp selects the original SDK size through the existing
wpad_set_kpad_status_size API. It does not skip the game input loop,
fabricate registers or bypass the original game's ABI.

The actual HLE synthetic canary test reproduced the old overwrite, then
verified intact surrounding bytes with the installed game layer.

## Verified runs

- Ten seconds with private main/stack probes: exit 0 on bounded timed exit,
  510 GX frame copies, 3,563 draw commands, zero detected saved-slot
  overwrite events. Original LoadFrontend appeared in live guest stack.
- Thirty seconds after removing register probes, retaining main marker:
  exit 0 on timed exit, 1,507 GX frames, 124,851 draws, 1,759,320 vertices,
  13,363 display lists, 7,219 EFB copies, 237 draw-done events.
- Independently rebuilt headless runtime with no private instrumentation:
  ten seconds, exit 0, 518 frames, 3,619 draws.
- Reproducible wrapper passed native core link, headless runtime link,
  and actual HLE canary regression. It links 180 prior core/generated
  objects and 13 headless/runtime units.

These establish original main execution, frontend-loading activity and
sustained headless GX command production. They do NOT establish successful
rendered presentation, menu interaction, gameplay, audio fidelity or
Windows native execution. The absent SDL3 renderer means zero actual
host presents; the headless GX parser does not perform graphics output.
Boot ROM fonts and DSP coefficient files are absent; network resource
manager initialization reports unsupported devices. Those remain runtime
differences requiring evaluation.

## Reproduce

After generating the original ELF translation privately, run:

```sh
python research/wiicompiled_undercover/headless_build.py \
  --generated /private/uc/generated --runtime /private/uc/wiikit/runtime \
  --core-build /private/uc/core-build --build /private/uc/headless --jobs 4
/private/uc/headless/wiiboot-headless /private/uc/extracted \
  --symbols /private/uc/generated/symbols.tsv --no-video --no-audio \
  --watch 10 --quit-after 30
```

All original game inputs, outputs, source copies and logs remain private.
The actual headless test uses upstream WiiKit (MIT) without SDL3 and
explicitly disabled output; this is a diagnostic configuration only.

The normal CMake build now includes wiikit_extra.cmake so the same
verified KPAD ABI selection applies to the SDL3/Windows wiiboot target.
That integration has not been built with SDL3 or tested on Windows.
GitHub Actions remains blocked by Drive permission errors; no public
permissions or credentials were modified. Next goal: actual SDL3/OpenGL
renderer link, visible frame, frontend input, and native Windows run.
