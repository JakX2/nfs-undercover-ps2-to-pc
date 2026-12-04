# WiiKit native-link comparison

The primary WiiCompiled experiment remains independent. This bounded
comparison is motivated by WiiKit's direct ELF support, generated CMake
graph, name-based hook registration, and existing full hardware runtime.
Pin: https://github.com/vs-sr-dev/wiikit/tree/a60fb598e1e1482be8e674187b088bc5a81cd4f4 (MIT).

Castaways Recompiled is a useful reference for WiiCompiled, but its
`runtime/src/hle/os/os_init.cpp`, `os_scheduler.cpp`, `storage/dvd.cpp`
and `runtime/include/native_cpu_calls.inc` contain title-specific
registrations, SDA offsets, globals and callbacks. Do not copy or
blindly remap them. They require independent SDK identity, ABI, struct
and global-layout evidence. WiiKit's generic hook names avoid the
initial hardcoded-address problem; name matches still need ABI checks.

The new workflow authenticates the same original ELF/DOL, translates
the ELF with the unmodified WiiKit compiler, checks the generated
dispatch table against its report and the original named function
addresses, and uses Clang/SDL3 to compile **both** `linkcheck.exe` and
`wiiboot.exe`. Running the former only verifies the dispatch-table
count and host link. Missing functions, unresolved jump tables,
unsupported instructions and bad targets remain separately reported.
No interpreter substitution, fake resources or claimed guest boot.
Public logs contain only aggregate counts, stages and exit codes.
Private data and binaries are deleted at job completion.

Owner-local reproduction, from a private workspace with Python,
Clang, CMake, Ninja, SDL3 development files and pinned WiiKit checkout
named `wiikit`:

```powershell
python research/wiicompiled_undercover/run_wiikit_build.py --upstream C:\private\wiikit --elf C:\private\NfsMWRelease.elf --dol C:\private\NfsMWRelease.dol --work C:\private\uc-wiikit --jobs 4
```

If the runtime links, the next real boot requires the matching Wii disc
extraction. WiiKit's boot.cpp explicitly loads sys/main.dol, sys/boot.bin,
sys/fst.bin, sys/bi2.bin and optionally tmd.bin and disc/region.bin.
Keep the original files hierarchy under files/. Supply the original
disc's system metadata, not generated placeholders. Verify main.dol's
identity against the ELF before executing. The present Drive UC WII
listing has separate NfsMWRelease.elf/.dol and NFS assets; the actual
disc-system files have not been verified available. Use a private local
disc extraction for continuous boot. No public game-derived outputs.

```powershell
C:\private\uc-wiikit\build\wiiboot.exe C:\private\extracted --no-video --no-audio --watch 30 --quit-after 30
```

A timed exit is NOT evidence that main ran or a frame was rendered.
Inspect private runtime diagnostics and compare original execution.
