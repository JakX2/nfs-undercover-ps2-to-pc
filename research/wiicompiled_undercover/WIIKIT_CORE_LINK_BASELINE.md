# Original-image WiiKit core-link baseline (2026-12-04)

## Verified local results

Private direct retrieval through the connected Drive account provided
NfsMWRelease.elf and NfsMWRelease.dol. Both SHA-256 digests matched the
approved originals. The WiiKit ZIP's Git archive comment identifies
a60fb598e1e1482be8e674187b088bc5a81cd4f4; ZIP integrity test passed.
This is archive identity evidence, not independent verification of every
file against the upstream Git tree.

The unmodified WiiKit translator ran on the original ELF:

- 27,944 units (3 unnamed gaps)
- 27,986 entries (42 within units)
- 1,413,006 emitted instruction instances
- 402 resolved switch tables, 2 unresolved
- 0 bad direct branch targets
- 51 functions marked hookable, 0 data symbols
- 1,638 unsupported .long words, all in two unnamed gaps; 1,623 are
  zero words. These are not established executable paths or proven
  padding. The remaining 15 words and the unresolved tables require
  investigation before claiming complete translation.
- All 27,941 distinct named sized ELF function addresses represented.
- 174 generated recompilation C++ shards.

Clang x86-64 Linux compiled all 182 C++ units (174 shards, three generated
support units, five upstream core/stub/linkcheck units). The native
linkcheck executable ran successfully and reported 27,986 linked functions.
The executable is approximately 46 MB. The new core_link.py wrapper was
also run successfully on the same generated tree, using an incremental
Ninja build. The host binary is a native ELF64 executable.

**No guest startup was executed.** The hardware-free services_stub.cpp
deliberately aborts on hardware access; it is only a link test. SDL3 was
not installed and external DNS failed in the local environment. Full
hardware linking, Windows linking, actual original entry execution,
rendering, audio and gameplay remain unverified.

## Reproduction (Linux host)

Use an owner-private work directory, approved original ELF and a pinned
WiiKit source directory named wiikit. Python, Clang and Ninja are required;
SDL3 is not required for this core-only test.

```sh
export PYTHONPATH=/private/uc
python -m wiikit.recomp /private/NfsMWRelease.elf --out /private/uc/generated --no-comments
python research/wiicompiled_undercover/core_link.py --generated /private/uc/generated --runtime /private/uc/wiikit/runtime --build /private/uc/core-build --jobs 4
```

This wrapper expects the original-image identity verification and
translation to have been performed separately. No original executable,
generated source, raw private log, object file or linked game-derived
binary is committed.

## Disc and CI blockers

The original boot header, FST and TMD were retrieved privately and parsed.
The Wii header magic is correct, the FST is 228 bytes, and the TMD requests
IOS55. The uploaded disc main.dol digest matches our approved executable.
The FST has nine non-root entries, including the NFS directory and its
original ZDIR and four ZZDATA container files. Those containers total
2,550,343,832 bytes (including ZDIR). Current Drive NFS resources are
separately unpacked/archived, not a verified original disc file tree.
A faithful full boot needs the actual FST layout and original containers,
or a separately verified game-specific filesystem adaptation. Do not
substitute reconstructed or empty assets. The original DOL and ELF also
appear as file entries in the disc FST.

Both authenticated hosted attempts at bcd6f8f failed with the sanitized
drive_permission_or_missing_file reason before translation (WiiCompiled
47240225440 and WiiKit 47240225436); source tests passed. The connector
can read the originals, but runner credentials/file IDs need separate
verification. No sharing changes were made.

Next: build WiiKit's full hardware runtime with SDL3, resolve CI
authentication, obtain the matching disc container tree for a real boot,
and investigate genuine unsupported control-flow/instruction cases.

## Authentication recovery

Configured file IDs are now optional when the service account can list a
unique exact-name, exact-size, exact-SHA256 match for each original. The
full downloaded SHA check remains mandatory; existing valid IDs are tried
first and only permission/missing-ID errors allow discovery. No metadata
or file IDs are printed. Six synthetic tests passed for the lookup module
on December 4; the authenticated integration retry is not yet verified.
