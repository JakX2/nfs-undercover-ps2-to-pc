# Offline vehicle geometry inventory

2026-12-05. Read-only research tool, not a game runtime modification.
Run using Python 3, from this directory:

```sh
python -m unittest -v test_audit_vehicle_geometry
python audit_vehicle_geometry.py /private/CARS.zip /private/extracted-cars --output /private/inventory.json --hash C8513478 --name COPMIDSIZE_KIT00_DAMAGE0_BODY_B
```

Extract the complementary CARS.7z privately first. The tool takes ZIP
archives or extracted directories, not 7z directly. Output path must
not exist. Keep generated inventory private; it is not a distributable
asset pack. Model counts are records, not distinct cars or triangles.

Actual local inventory of both original archives:
- CARS.zip: 42 geometry containers, SHA256
  2405881d831cb531266f477f1bca8dfc7377ed7e1cc193bb72935deff2e88c0c.
- CARS.7z: 58 geometry containers, SHA256
  b493046dd9d1f460953c7db95f67ff581d48d495332a27e5d24ef4ecb33be57a.
- 100 containers, 45,727 model records, 0 container errors.
- 12,831 raw records with metadata name/hash matches;
  32,896 wrapped records (3,801 multi-block).
- 1,013 records match common name probes or supplied name probes.
  Those matches are not decoded-name verification for wrapped assets.

The initial pass wrongly rejected trailing type-zero padding chunks
and later rejected four RAWW blocks in CAYMANS, CUDA, SL65 and SLR.
Corrected the padding handling and recognized the RAWW v1 wrapper.
JDLZ/HUFF/RAWW declared extents and exact decoded-destination coverage
are checked. No payload decompression or mesh semantic validation in
this reusable first-pass tool. Earlier police-specific local decode
is separate evidence. 64 MiB container/model size limit.
Supports indexed models and sequential raw models with hash tables.
No assumption that every container represents a vehicle.

Query C8513478 returned WHEELS4/GEOMETRY.BIN raw model
KONIG_STYLE01_18_25_C, confirming type 26's sampled wheel
identity, NOT its vehicle name. Query 53AE367A and explicit
COPMIDSIZE_KIT00_DAMAGE0_BODY_B returned matching indexed
records, with sizes 1912 and 40380. Actual numeric vehicle
ID mapping still needs a non-wheel model hash or original type table.
No runtime geometry policy change; corrected police pilot still
requires Windows validation.

Seven synthetic unittest methods passed (hash, raw name, indexed
out-of-order RAWW, malformed extents, hash mismatch, malformed
wrapper fields, trailing chunk). Exact tested blobs:
audit_vehicle_geometry.py ae7bedf9ea539479622acedc77eb2d70489303f1
test_audit_vehicle_geometry.py 65b7c62addf33380b765f81f6289b2f4a0baadaf.
No game data or generated translation committed.
