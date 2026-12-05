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
  Logs include up to 128 initialization records and 32 A selection records.

This is a research probe, not a confirmed visual enhancement. Do not enable
it in the public alpha or assume a change to the menu car: NIS and other
usage classes are intentionally excluded. Traffic stays on the original
path; the trace captures initialization ranges including traffic. The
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
