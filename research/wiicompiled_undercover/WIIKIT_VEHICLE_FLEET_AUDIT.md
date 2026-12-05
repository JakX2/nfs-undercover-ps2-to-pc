# Joined vehicle fleet geometry audit (2026-12-05)

Read-only join of previous tested type/geometry inventories.
Rechecked local source blobs ae7bedf9ea539479622acedc77eb2d70489303f1
(geometry) and 2a5e28b4f0ab48a8c74ef44dd631d02f78ff2336 (types).
Rechecked private original archive SHA256 values against earlier docs.
No new payload decoding in this pass. Inputs are existing private JSON
outputs, not new runtime bindings.

```sh
python -m unittest -v test_audit_vehicle_fleet
python audit_vehicle_fleet.py /private/types.json /private/inventory.json --output /private/fleet.json
```

Actual run: vehicles=80 unmatched=0 extra_families=20
matched_records=33508 total_records=45727. Remaining 12219
records are in additional containers, including shared customization
assets and unregistered A4/GTI families. Do not equate 100 geometry
containers to 100 playable cars.

Match family names to type table with exact normalized final path,
reject ambiguous duplicate containers, duplicate hashes, incomplete
inventories, inconsistent raw-name provenance and invalid type metadata.
Probe BASE, KIT00_BODY, KIT00_DAMAGE0_BODY, KIT00_DAMAGE1_BODY,
KIT00_FRONT_TIRE for A-E. 987 candidate records: 323 raw-name verified,
664 wrapped hash-only, no raw-name conflicts. Missing candidate does
not prove absence of all alternate model names; hash-only is not
decoded name confirmation. Decoded byte lengths are not triangle counts.
Stock wheels do not establish availability of configured aftermarket wheels.

All ordinary IDs 0-38 have BASE ABCD, KIT00_BODY ABCDE,
KIT00_FRONT_TIRE ABCD. All 27 class-2 types have KIT00_BODY ABCDE
and at least ABCD stock front wheel candidates. Only 19 have
BASE ABC; trailers and some special vehicles lack expected base.
All 43 class-0 types have ABCDE regular body candidates, but
class 0 includes nonordinary types, not all race opponents.

Observed police exceptions:
| ID | Family | DAMAGE0_BODY | DAMAGE1_BODY | FRONT_TIRE |
| --- | --- | --- | --- | --- |
| 72 | COPMIDSIZE | ABCDE | ABCD | ABCD |
| 74 | COPGHOST | ABCDE | ABCD | ABCD |
| 76 | COPGALLARDO | BCDE | BCD | BCD |
| 77 | COPMUSTANGGT | ABCDE | ACD | ABCD |
| 78 | COPVIPER | ABCDE | ABCD | ABCD |
| 79 | COP911GT2 | ABCDE | ABCDE | ABCD |

Prior police-specific decoding independently checked these records.
Do not globally force A on Gallardo; missing indexed A damage bodies
and wheels. Mustang damage1 body lacks expected B; do not assume
A->B fallback works for all damage configurations. COPMIDSIZEINT
ID73 has expected regular body/front tire A only; role not verified.

Next bounded traffic candidates (raw names verified, sizes include
model record headers, not only mesh data):
| ID | Family | Body A/B/C bytes | Front tire A/B/C hashes |
| --- | --- | --- | --- |
| 49 | TRAF4DSEDB | 57988/39452/22888 | 610E89A4/610E89A5/610E89A6 |
| 52 | TRAF4DSEDC | 48676/38532/27104 | 2D35B805/2D35B806/2D35B807 |
| 60 | TRAFPICKUPA | 55132/37188/22884 | ACFB695B/ACFB695C/ACFB695D |

Observed original range 2:4/2:4, usage4/class2. Retain SEMI
and TRAILERA as separate investigation targets due to articulated
geometry and wheel topology; do not expand just from archive names.
Future traffic pilot should check exact body hashes and residency;
tire promotion must wait for live slot evidence. Larger LOD letters
are not necessarily more detailed: sedan B tire A record is smaller
than B/C and sedan C tire B/C have equal size. Size is not enough.
For next opponent expansion, IDs 3,13,31,37 have render evidence
and stock ABC candidates. IDs 12,14,20 only initialization evidence
so far. Existing corrected police type72 and opponent A pilots
still need Windows validation before preset integration.

Seven actual local unittest methods passed. Actual original-derived
JSON join succeeded. Exact tested source blobs:
audit_vehicle_fleet.py a0c49e5f36a63a3c4157d90b0b5c100705fd4c68
test_audit_vehicle_fleet.py 40d934b1613acc56f86e31060eb663dc3a291624
No source/runtime changes to loader, presets, or public release.
No original assets or generated private inventory committed.
