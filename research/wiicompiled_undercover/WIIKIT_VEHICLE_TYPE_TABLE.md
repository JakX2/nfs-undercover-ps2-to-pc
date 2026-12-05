# Original vehicle type table (2026-12-05)

Retrieved owner-private GLOBAL.7z from project Drive,
SHA256 d2ed794059a80d38e72abe6b3ead1b2a3f3a9d7d1bcc5b903e7872db527c8421.
Uncompressed GLOBALB.BUN SHA256
ae2ca0d324d563a0d3d3b9b6930159dfcdd6fa6714256572b0c8a116411b8409,
5,002,204 bytes. Original executable SHA256 remains
16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4.

The table is a top-level little-endian 0x34600 chunk at
file offset 0x3f7210, payload 0x4108, eight 0x11 padding
bytes then 80 records of 0xd0 bytes. Full BUN has 204
well-bounded top-level chunks; exactly one such table.
Record +0/+0x10 duplicated 16-byte name, +0x20 32-byte
geometry path, +0x90 explicit little-endian ID, +0x94 class.
Every ID equals its record position. Every name/path matches.
Initially attempted too-wide path field through +0x90;
rejected real data because other fields begin at +0x40.
Corrected to 32 bytes and reran all tests and real parse.
Original manufacturer text is not used as authoritative
car identification (e.g. SL65 record has PORSCHE).

Class distribution: 43 class 0, 10 class 1, 27 class 2.
Class 0 includes player police variants and TRAFPRIS;
these are not 43 ordinary opponents. Class 1 includes
COPHELI ID71 (observed usage5); do not broaden police car
policy to it. Class 2 includes trailers and semi truck.
Numeric class and dynamic usage remain separate guards.

Confirmed targeted opponent names:
4 CAMARO, 9 ECLIPSEGT, 18 CUDA, 22 240SX,
26 CHARGER69, 30 CHALLENGER71.
Other observed opponent IDs:
3 MUSTANGGT, 12 CAYMANS, 13 CLK500, 14 DB9,
20 350Z, 31 MAZDASPEED3, 37 MUSTANGSHLBYO.
New observed traffic:
42 SEMI, 45 TRAILERA, 49 TRAF4DSEDB,
52 TRAF4DSEDC, 60 TRAFPICKUPA.
Police table confirms previous wheel-based mapping
72 COPMIDSIZE, 74 COPGHOST, 76 COPGALLARDO,
77 COPMUSTANGGT, 78 COPVIPER, 79 COP911GT2.
Remaining class-1 IDs 70 COPSUV, 73 COPMIDSIZEINT,
75 COPSUVL plus 71 COPHELI. Their runtime usage/residency
is not established by the table alone.

Reproduce privately:
```sh
python -m unittest -v test_audit_vehicle_types
python audit_vehicle_types.py /private/GLOBAL/GLOBALB.BUN --output /private/types.json
```
Five synthetic test methods passed. Actual original file
parsed 80/80, no error. Exact tested source blobs
2a5e28b4f0ab48a8c74ef44dd631d02f78ff2336 and
5971ec3e73a4672222e70e5b3b912b512a024312.
Only original-free parser, tests and research conclusions
committed; generated table and original assets stay private.
Read-only audit, no runtime changes, no rebuild required.
Next: join private generated type table with existing
geometry inventory, compare available model tiers, then
use live coverage and usage guards for any expansion.
Corrected type-72 pilot still awaiting Windows evidence.
