# Vehicle LOD restoration: first development-only experiment

RX9E69 owner ELF SHA-256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0.
No game assets, translated game source or binary are included.

## Evidence

RideInfo::Init (803E33E0) establishes model range limits before model hash
collection; the normal player path is B-only (index 1), with separate
debug and special-use paths. The original traffic/special category 2 path
sets both main ranges to 2..4 (C..E). CarRenderInfo::Render (803D3F14)
uses projected-size thresholds, including traffic-specific thresholds,
and clamps against its permitted range. ForceCarLOD, ForceTireLOD and
CarGuysSeeAllLODS exist; blindly forcing a renderer index does not prove
that the corresponding model has been loaded.

Owner-private Audi A4 and Golf GTI geometry files contain distinct named
A/B stock body chunks. A4: 63372/39012 bytes; GTI: 34384/25264 bytes
(chunk sizes, not polygon counts).
The full owner CARS.7z archive also contains 20 traffic geometry files;
19 contain the corresponding named KIT00_BODY_A/B/C strings (taxi, sedans,
coupe, ambulance, camper, minivan, pickup, SUV, service trucks, etc.).
TRAFPRIS does not expose those names through the same ASCII scan.
Names alone do not prove distinct geometry, vertex counts, or runtime
availability. No Carbon PC geometry comparison has been completed.

The uploaded nfsuc-main.zip abandoned project is an early scaffold with
no usable vehicle renderer; this investigation uses original symbols and
private local translation instead.

## Experimental build

Default OFF, opt in only on the development branch:
```bash
cmake -S C:/UC-private/build-work/generated -B C:/UC-private/build-integrated -DUC_PC_CAR_LOD_RESEARCH=ON
cmake --build C:/UC-private/build-integrated --target wiiboot --parallel 6
```

Runtime modes (set before opening the existing PowerShell launcher):
- UC_PC_CAR_LOD=original (default): no range or render selection changes.
- UC_PC_CAR_LOD=trace: bounded initialization logs, no writes to game state.
- UC_PC_CAR_LOD=player-a: widen only ordinary player B-only primary and
  alternate ranges to A..B before original loading; retain original
  distance-based body selection, and keep B tire selection. If A is absent,
  aliases B throughout, or has invalid model/solid pointers, retain B.
  Logs include up to 32 initialization records per usage and 32 A selection records.

This is a research probe, not a confirmed visual enhancement. Do not enable
it in the public alpha or assume a change to the menu car: NIS and other
usage classes are intentionally excluded. Traffic stays on the original
path; the trace captures initialization ranges and original traffic render choices. The
render-time validation scans regular parts on A selections; its cost and
coverage of special parts remain unmeasured.

## Validation

Private translation generated with --no-comments and the existing AEMS
hooks. Both actual changed translation shards compiled successfully in
an isolated CMake object target. Exact helper test passed locally under
ASan/UBSan, covering original/trace, excluded usages and categories,
widened player range, valid A, missing A, aliased model hashes, invalid
pointers, and B/tire fallback. Tested source blob IDs:
pc_car_lod.h 5880aea92af5cf59dc19d8c12bfdec6e8e8f552f;
pc_car_lod.cmake 39923bbe389c388370386f1e42b687b189f805db;
test_pc_car_lod.cpp 5a1723f4d44c00b96bc4cc1bb0b50785e8b475c2.
Full integrated Windows rebuild, owner gameplay and visual verification
are pending. Fingerprint mismatches are deliberate configure failures.

Next: capture actual traffic usage/class and ranges in trace mode,
inspect named traffic mesh chunks for genuine detail differences, then
test a separately gated higher-detail traffic range and safe fallback.
Keep physics, AI and streaming budgets intact; measure memory and
frame timing before enabling higher detail by default.

## Follow-up: confirmed traffic body chunks and read-only diagnostics

Parsed the original 0x80134000 geometry container and its bounded
0x80134010 model chunks for all 20 available traffic geometry files.
19 have individually named A/B/C/D/E body chunks. Examples (payload
bytes, not polygon counts):

| Vehicle | A | B | C | A/C |
| --- | ---: | ---: | ---: | ---: |
| Taxi | 52472 | 31384 | 24552 | 2.14 |
| Camper | 23908 | 14816 | 7908 | 3.02 |
| Sedan B | 57980 | 39444 | 22880 | 2.53 |
| SUV A | 64340 | 39260 | 26204 | 2.46 |
| Minivan | 55540 | 40524 | 25256 | 2.20 |

Across those 19 body sets A/C is 1.21–3.02. TRAFPRIS was not
identified with the same body-name pattern. No proprietary geometry
is published. Chunk sizes establish distinct stored records, not
triangle counts or exact Carbon equivalence.

The trace now records traffic usage 4 at the original final renderer
selection. It reports original body/tire indices, permitted ranges,
and regular part slots with bound A/B/C model solid pointers, at most
64 distinct type/body combinations per process. Init log limits are
per usage, preventing the frontend from consuming traffic's budget.
No traffic range, render choice, streaming, or gameplay state is
modified. Sample output fields: UC_CAR_LOD traffic type=... body=...
tire=... range=... bound_A=... bound_B=... bound_C=... valid=...
The scan is deliberately conservative; the first occurrence of a
type/body combination is not proof of later residency or model validity.

The new helper test passed locally under ASan/UBSan, including the
traffic no-write invariant, pointer rejection, bound-slot counts and
duplicate-log suppression. Both actual patched translation shards
recompiled successfully in the isolated CMake object target.
New exact tested blobs: pc_car_lod.h 8fc0382a81a3281ccb5119c0bf157a5b31e757ec;
test_pc_car_lod.cpp 32d4c8868e5d8019648d41c20040d0d1c547043d.
Integrated Windows runtime verification remains pending.

Run trace mode in free roam near several traffic types before attempting
a separate traffic-specific A/B range expansion. If the high-detail
models are not resident, the loader and memory budgets need investigation
before selecting them. Do not force A on all traffic.
