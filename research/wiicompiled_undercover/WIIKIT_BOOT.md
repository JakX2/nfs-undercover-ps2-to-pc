# Genuine WiiKit boot probe

The native-link experiment and this probe are separate. A linked executable
or a timed host exit does not demonstrate guest startup or gameplay.

WiiKit at a60fb598e1e1482be8e674187b088bc5a81cd4f4 expects an original disc
extraction, with sys/boot.bin, bi2.bin, apploader.img, main.dol, fst.bin
and files/ containing the unmodified FST hierarchy. Optional tmd.bin and
disc/region.bin influence IOS and video setup. Do not invent these files.
The Drive UC WII listing has a matching ELF/DOL pair and game resources,
but does not currently list the disc-system directory. The extracted retail
main.dol might differ from our symbolized executable; the validator reports
this rather than silently mixing builds.

From Python 3.11+:

```powershell
python research/wiicompiled_undercover/wiikit_boot.py --disc-root C:\private\extracted
python research/wiicompiled_undercover/wiikit_boot.py --disc-root C:\private\extracted --exe C:\private\uc-wiikit\build\wiiboot.exe --work C:\private\uc-wiikit-boot --seconds 30 --video
```

The first command validates the pinned DOL digest, Wii header, FST size,
directory bounds, member names, and extracted resource sizes. The second
also executes the linked runtime with bounded time, no audio, and a private
raw log. Without --video it uses WiiKit's headless mode. The upstream
GX/video summary is parsed into aggregate counters; a timed exit without
guest frames is not accepted. GX frame counters do not establish frontend,
correct visuals, or gameplay. File sizes do not authenticate asset contents.
The probe deliberately leaves verification of those outcomes to actual
owner execution and comparison against the original.

All four synthetic unit tests passed locally on December 4, 2026.
No original disc, runtime boot, or visible frame was tested here.
