# AX restart at first race load (2026-12-04)

## Windows owner evidence
The owner built and linked all 27,986 entries on Windows with Clang,
ran the original startup and both-bank AOT adapter on an RTX 4060
Laptop GPU, and reached the rendered 3D main menu (59.9 FPS title-bar
reading). Keyboard 2 is the on-screen Accept button; race selection
successfully reached the loading screen. Audio output was disabled.
This does not establish a steady-state benchmark or gameplay.

At the race transition the log shows mail CDD10002, then AI and AX
reinitialization. Eleven consecutive watchdog reports remain in
__DSP_boot_task+0x24 via DSPAddTask, AXInit, Snd::System::ReInit,
EAXSound::LoadInGameSoundBanks and RegionLoader::LoadHandler.
The GX counters remain unchanged at 13,313 frames, despite watchdog
activity and varying decrementer values. This is a guest DSP mailbox
wait, not a confirmed renderer crash. The translated boot task's
first loop waits for an incoming DSP mail.

## Protocol fix
Pinned WiiKit a60fb598 handled AX list messages and continue, but
only logged CDD10002. Protocol reference: Dolphin public
Source/Core/Core/HW/DSPHLE/UCodes/UCodes.h identifies CDD10002 as
MAIL_RESET; AX.cpp documents transition back to ROM; the ROM
announcement is already implemented in WiiKit. No Dolphin source
is copied into this patch.

The build-local hw.cpp modification handles this specific AX reset
mail by retiring stale task mail/IRQ, clearing command-list state,
selecting ROM and invoking the existing ROM start routine. It does
not modify game code, skip the guest DSP wait, change AI/ARAM flags,
reset the host timer, or disable audio. The patch validates the pinned
upstream hw.cpp SHA256 and leaves the upstream checkout unchanged.
This is a narrow restart fix, not a comprehensive DSP task scheduler.

## Verification
- CMake configured the actual translated image with AEMS adapter and
  generated the hardware source copy; diff contains only the AX
  reset branch.
- Patched real hw.cpp compiled and linked into a native Linux game
  executable using existing verified native objects.
- Synthetic C++ test with real MMIO and real AX mixer: unmodified
  hardware returned 4 at first restart (missing ROM mail).
  Patched hardware completed 3 boot cycles and 4 minimal AX command
  lists, including continue and two restart operations, exit 0.
- The CMake regression target was generated successfully. Windows
  compilation of this change, original race loading and audible
  output are not yet verified.

## Owner retest
From CLANG64, in the existing port checkout:
    git pull --ff-only
    cmake -S C:/UC-private/build-work/generated -B C:/UC-private/build-work/build
    cmake --build C:/UC-private/build-work/build --target wiiboot uc_dsp_restart_test --parallel 6
    /c/UC-private/build-work/build/uc_dsp_restart_test.exe

Expected: UC_DSP_RESTART_TEST boot_cycles=3 mix_cycles=4 passed=1
Then launch the existing AEMS-enabled game and retry the same race.
The existing CMake cache preserves UC_AEMS_NATIVE_DIR. Observe the
UC_DSP_AX_RESTART rom_ready=1 marker and any subsequent new error.
Keep all original data and generated files private.
