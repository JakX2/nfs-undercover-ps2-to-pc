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

## Windows trace confirmation and traffic-b experiment

Owner Windows trace in free roam at internal scale x3 (EFB 1920x1584)
confirmed types 47, 48, 50, 51, 62 and 63, all usage 4/class 2 with
primary and alternate ranges 2..4. Original body selections 2,3,4
were observed. Every recorded type had zero bound A and B regular
model slots and six or seven bound C slots, with valid=1. The trace
establishes no bound A/B models in these render objects; it does not
prove that the corresponding resource bytes are absent from all RAM.

New opt-in mode UC_PC_CAR_LOD=traffic-b widens the two RideInfo ranges
from C..E to B..E only for those six observed IDs, exact usage 4 and
class 2. Original model loading/refresh proceeds normally. A remains
excluded to limit the first experiment's memory pressure. At the
original projected-size threshold branch, preserve the traffic-table
choice for the widened range. At final primary body/tire selection,
reconstruct the original C..E choices from the existing size buckets
and explicit overrides, replacing C with B only in the closest body
band when the regular B part pointers/solids are valid and cover C,
with at least one distinct model hash. Otherwise retain C. D/E and
the primary tire selection are restored to the original indices.
All other usage/type combinations remain unmodified. Later auxiliary
render paths also read the range; their equivalence is not proven.
Bounds, special parts, pool sizes, streaming budgets and resource
residency remain to be verified; pointer checks are not complete
asset validation. No intentional physics or AI changes.

Keep UC_PC_CAR_LOD_RESEARCH=ON for the private build and export
UC_PC_CAR_LOD=traffic-b before opening the launcher. New init traces
should show expanded=1, render ranges 1:4/1:4, and bound_B>0; body=1
confirms the final primary body choice. If the range expands but
bound_B stays zero or body never selects 1, trace the loader and
refresh rather than forcing indices. If rendering or loading fails,
exit and relaunch with UC_PC_CAR_LOD=trace or original. Do not mix
player-a and traffic-b; they are mutually exclusive experiments.

Validation: extended synthetic helper assertions passed under
Clang ASan/UBSan, including exact type/class/range eligibility,
sentinel handling, nearest-band selection, original far bands and
tire/debug override selection, missing or aliased geometry, and
invalid model pointers. Both actual generated RX9E69 object shards
compiled in the existing isolated CMake target with fingerprint and
threshold-anchor checks. Exact tested blob IDs:
pc_car_lod.h 3cf7a8405a614c7a452e3e4f0183d7dd94b0526f;
pc_car_lod.cmake 4df4af84cdc7fe6090bc079256f72bc3a1799f13;
test_pc_car_lod.cpp 08eeb0eb4903ad055037367fcad54c084d759488.
No integrated Windows boot, visual comparison or memory/performance
benchmark for traffic-b has been performed yet. The public pre-alpha
is unchanged.

## Owner Windows runtime result: traffic-b (2026-12-05)

Owner-provided Windows startup and gameplay trace following commit
1139665a82d0008668d45702f2a82925df88997e: NVIDIA RTX 4060 Laptop GPU,
OpenGL 4.5, x3 internal resolution (1920x1584). All six eligible
traffic IDs logged expanded=1 at initialization, with the original
2:4/2:4 values printed because the initializer snapshots the ranges
before writing the new minimum. Later render logs show 1:4/1:4.

| Type | Expanded | Bound A/B/C regular slots | Observed body/tire indices |
| --- | --- | --- | --- |
| 47 | yes | 0/6/6 | 4/4, 3/3, 1/2 |
| 48 | yes | 0/7/7 | 4/4, 3/3, 1/2 |
| 50 | yes | 0/7/7 | 4/4, 3/3, 1/2 |
| 51 | yes | not sampled | not sampled |
| 62 | yes | not sampled | not sampled |
| 63 | yes | 0/6/6 | 4/4, 3/3, 1/2 |

All twelve supplied traffic render records report valid=1. The four
observed render types select B bodies in the closest band, with C tires
and original D/E selections farther away. The code only promotes the
nearest body after checking regular B slot coverage and at least one
distinct model hash relative to C. This confirms Windows execution of
the B loading/binding and primary selection path for these four types,
not visual fidelity, global memory residency, full race completion, or
long-term stability. Type 72 (usage 3/class 1) remains unexpanded.

Next: compare original and traffic-b visually at the same camera and
internal resolution, including headlights, wheels, shadows and damage;
compare frame timing and guest pool pressure in dense traffic and
during streaming. Once those checks are satisfactory, test a separately
gated A..E experiment on one confirmed traffic type first, requiring
regular A coverage and distinct hashes, with B then C fallback and
original tire and distant bands. Do not equate bound slot counts with
polygon counts or treat host RAM capacity as proof of guest pool
headroom. Keep the public pre-alpha and original default unchanged.

## Single-type traffic A pilot (2026-12-05)

Owner confirms visible improvement with traffic-b. No matched screenshots,
guest pool telemetry or timing comparison were supplied. Add opt-in
UC_PC_CAR_LOD=traffic-a: only type 48 (usage 4/class 2, original
C..E ranges) expands to A..E; the other five eligible traffic types
retain B..E as in traffic-b. The existing threshold anchor and final
selection hooks are unchanged. Reconstruct the original primary
body/tire choices, then promote only the closest body band. Require
valid regular B coverage of C and distinct hashes first; then A must
cover both B and C and differ from both by at least one model hash.
If A is incomplete, aliased or fails pointer checks, keep B; if B
fails, keep C. D/E, explicit debug overrides and primary tires retain
the original choices. A near-body success should log type=48 body=0
tire=2 range=0:4/0:4 bound_A>0. Other types should still show 1:4/1:4.
A mode is not a general all-traffic A setting.

Validation: exact baseline helper and test blobs matched GitHub before
editing. Existing and extended synthetic assertions passed with Clang
C++17 -Wall -Wextra -Werror -O1 -g -fsanitize=address,undefined
-fno-sanitize-recover=all. Tested helper blob
6e01a0954caaff6fe16d8cd86ee8e370a8e03999; test blob
58a31a04e010843bfa105fa97869ecad24f07c95. Tests cover eligibility,
A/B/C fallback, incomplete slots, aliases against B and C, invalid
addresses, original distant bands and overrides, and B control types.
No original generated shards or integrated executable compiled in this
session. Actual A binding, visuals, streaming, auxiliary paths,
memory pressure and frame timing are unverified. A failed runtime
loader cannot be rescued by render-time fallback; revert to traffic-b
or original if loading fails. Do not enable by default or distribute
with the public pre-alpha.

## Owner Windows result: type 48 A pilot (2026-12-05)

Owner runtime logs following 1d654c1bf2427553a3174730e8737dbc02de4e93
confirm the pilot reaches gameplay at x3 internal resolution on the
RTX 4060 Laptop GPU. Initial A launch had a black screen and
"gx: unknown command 66: the stream is lost from here" before any
eligible traffic initialization. The next B-mode run reached gameplay,
and a subsequent A-mode run reached gameplay without that error.
The startup FIFO failure remains unresolved; these results neither
prove it is caused by A nor establish its independence from A.

The successful A trace reports:

| Type | Range | Bound A/B/C regular slots | Observed body/tire indices |
| --- | --- | --- | --- |
| 47 | 1:4/1:4 | 0/6/6 | 4/4, 3/3, 1/2 |
| 48 | 0:4/0:4 | 8/7/7 | 4/4, 3/3, 0/2 |
| 50 | 1:4/1:4 | 0/7/7 | 4/4, 3/3, 1/2 |
| 51 | 1:4/1:4 | 0/7/7 | 4/4, 3/3, 1/2 |
| 62 | 1:4/1:4 | 0/7/7 | 4/4, 3/3, 1/2 |
| 63 | 1:4/1:4 | 0/6/6 | 4/4, 3/3, 1/2 |

All 18 sampled records report valid=1. Type 48 passes the primary
nearest-body promotion guard and binds one more regular slot for A
than for B or C. The extra slot's identity and visual contribution
are unknown. All five B controls reach their nearest B selection;
earlier B-only runs establish B for type 48 as well. Type 72
(usage 3/class 1) is still excluded.

This is Windows runtime validation of the A binding and selection
path for one ID, not confirmation of visual fidelity, a full race,
long-term streaming stability, or memory/performance headroom.
Keep the single-type pilot and B fallback while comparing matched
views and stress-testing dense traffic/streaming. Next expansion
should be separately opt-in, limited to the six known IDs, and
retain the proven single-type control. Do not change the public
pre-alpha or force higher tire detail during this comparison.

## All-six A expansion (opt-in)

UC_PC_CAR_LOD=traffic-a-all expands A..E for the six confirmed IDs
47, 48, 50, 51, 62, 63 only, with the original usage/class and C..E
range guards. Existing traffic-a remains the type-48 pilot with B
controls, traffic-b remains B-only, and original remains the default.
No changes to the threshold hooks, selection/fallback implementation,
primary tires, distant bands, other vehicle usages or renderer.

Focused test test_pc_car_lod_all.cpp passed locally on Linux with
Clang C++17 -Wall -Wextra -Werror -O1 -g -fsanitize=address,undefined
-fno-sanitize-recover=all and UC_PC_CAR_LOD=traffic-a-all. It covers
7200 combinations of ID, mode, usage and category, exact range writes,
idempotence, all-six nearest A selection, alias/missing A fallback to
B, invalid B fallback to C, D/E and original tire choices, forced
override, and rejection of mismatched ranges. Exact tested blobs:
pc_car_lod.h 6153ea65a2d1d3c140699cffb35a58616b8037fe;
test_pc_car_lod_all.cpp 46585cee12a677e87232f754e7945b7c762093ad.
Reproduce from this directory:
```bash
clang++ -std=c++17 -Wall -Wextra -Werror -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all test_pc_car_lod_all.cpp -o /tmp/test_pc_car_lod_all
UC_PC_CAR_LOD=traffic-a-all /tmp/test_pc_car_lod_all
```
The older regression suite was not rerun in this session; the new
test exercises the unchanged modes' traffic eligibility. Original
generated shards and integrated Windows executable not compiled here.

Owner test: rebuild with UC_PC_CAR_LOD_RESEARCH=ON, launch with
traffic-a-all, record all six IDs at close range. Expect 0:4/0:4,
bound_A>0 and body=0 tire=2 when the guards pass. B/C fallback does
not prove A is unavailable in the archive and cannot prevent a
loader failure. Compare against traffic-a and traffic-b under the
same workload; guest pool pressure, streaming, frame timing, visual
fidelity and intermittent startup GX desynchronization remain
unresolved. No public release changes.

## Owner Windows result: all-six traffic A (2026-12-05)

Owner trace following 4527cd7274a8a1126e6cab7286fbb6ef14a7d464
reaches gameplay on Windows at x3 internal resolution (1920x1584).
All six eligible IDs expand from C..E to A..E. The observed render
ranges are 0:4/0:4 and each ID selects body/tire 4/4, 3/3, and 0/2.
All 18 supplied render records have valid=1.

| Type | Bound A/B/C regular slots | Nearest body/tire |
| --- | --- | --- |
| 47 | 6/6/6 | 0/2 |
| 48 | 8/7/7 | 0/2 |
| 50 | 7/7/7 | 0/2 |
| 51 | 7/7/7 | 0/2 |
| 62 | 7/7/7 | 0/2 |
| 63 | 6/6/6 | 0/2 |

The six representative counts sum to 41/40/40; these are slot counts,
not unique assets, polygons, or total memory. Type 72 usage 3/class 1
remains unexpanded. No GX unknown-command error appears in this
supplied run; the earlier intermittent startup failure is not resolved.
No matched visuals, FPS, guest pool measurements, full race completion
or long-duration streaming results were supplied. This confirms
all-six A binding and primary selection, not complete asset validity.

Next investigation: identify the actual wheel/tire model slots and
the original wheel render selection path, including special parts,
damage, material and shadow dependencies. A body-slot count or the
body promotion guard alone does not establish that a higher wheel
tier is valid. Keep original primary tire detail and distant bands
until a separately gated, verified wheel experiment is available.
Preserve existing modes and public pre-alpha.

## Wheel investigation: regular part identity trace

The existing fingerprinted Render hook identifies the primary tire
selection at guest stack offset 0xAC4, independently of the primary
body index. The checked-in research does not establish which
regular slots (if any) or auxiliary model arrays are consumed by
the wheel render path. Do not equate bound body parts with wheels.

Add UC_PC_CAR_SLOT_TRACE=1, independent of the existing LOD mode.
Only with traffic-a-all, an exact widened traffic guard, closest
unforced body and tire bands and selected body/tire 0/2, sample
the 90 known regular slots once per eligible type per process.
Each nonempty slot prints A/B/C model hashes and state:
0 absent, 1 invalid model pointer, 2 unbound solid, 3 solid address
in guest RAM, 4 invalid nonzero solid pointer. No game memory
writes or changes to the previous selection result are introduced
by this diagnostic. At most 540 records from a single helper
instantiation; the actual count is expected to be far smaller.
The flag is off by default. These samples do not establish wheel
identity, solid validity, or persistent residency.

Validation: both existing LOD suites and new
test_pc_car_slot_trace.cpp compiled locally with Clang C++17
-Wall -Wextra -Werror -O1 -g -fsanitize=address,undefined
-fno-sanitize-recover=all and passed. Synthetic all-six run with
UC_PC_CAR_LOD=traffic-a-all and UC_PC_CAR_SLOT_TRACE=1 emitted six
slot records (one populated slot per type); with the trace flag
unset it emitted none. Focused test covers tagged model pointers,
all five status codes, invalid addresses/IDs, suppression of
duplicate scans and flag values 1, 0, unset and garbage.
Tested blobs: pc_car_lod.h 008784603a8c26b7f6bd932b95790ee1482d088c;
test_pc_car_slot_trace.cpp f51fabe7e31db2f652cb3439848e81b4a6737bbd.
No original generated shards or integrated Windows build were
compiled here. No proprietary executable or translated source was
accessed in this session; Drive folder listings did not expose the
needed symbol-bearing ELF. The slot trace must be correlated with
the private original model names/hashes and actual tire-index
consumers before implementing higher-detail wheel selection.
Keep all existing modes, tire choices and public release unchanged.

## Owner slot trace and tire B pilot (2026-12-05)

Owner Windows trace from 77164c9 has five near samples (types 47,
48, 51, 62, 63; type 50 did not reach the trace trigger). All
nonempty reported slots are bound state 3, with the expected
A-only slot 57 on type 48. Read-only examination of owner-private
CARS.7z matched all 67 distinct nonzero observed model hashes to
ASCII asset names using the recurrence h = (33*h + byte) mod
2^32, seed 0xffffffff, uppercase model names. Identified types:

| Type | Archive geometry directory |
| --- | --- |
| 47 | TRAFHA |
| 48 | TRAFSUVA |
| 51 | TRAF4DSEDA |
| 62 | TRAFVANB |
| 63 | TRAFTAXI |

| Regular slot | Confirmed name suffix (or shared name) |
| --- | --- |
| 0 | BASE_A/B/C |
| 23 | KIT00_BODY_A/B/C |
| 28 | KIT00_FRONT_WINDOW_A/B/C |
| 45 | KIT00_DRIVER_C (same hash at all three indices) |
| 57 | KIT00_ATTACHMENT1_A (type 48 only) |
| 84,85 | KIT00_FRONT_TIRE_A/B/C |
| 86 | LICENSE_PLATE_STYLE01_A/B/C (PLATES/GEOMETRY.BIN) |

The two tire slots reference identical hashes within a given car
and LOD. In TRAFSUVA/GEOMETRY.BIN, the separately bounded
little-endian 0x80134010 model chunks for front tire A/B/C have
payload sizes 2504/2308/2020 bytes, respectively; different
payload sizes are not polygon counts. Slot 86 is not a tire.

Read-only PPC inspection of owner main.dol, exact SHA256
16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4
(matches wiikit_boot.py), confirms Render's primary tire selection
stored at stack +0xac4 is subsequently capped against RideInfo
+0x2c (0x803D5D1C..0x803D5D3C), then used to index the regular
slot arrays at car +0x4f50 and +0x4f64 (0x803D5D5C..0x803D5D84).
The model references are consumed by the wheel material and draw
paths; the rear pair has an additional conditional detail
adjustment keyed to the range minimum (0x803D6260, 0x803D647C).
With the widened minimum 0, neither original nearest tire index
2 nor experimental index 1 equals that minimum. No new generated
patch anchors or game-code changes are needed. No original data,
disassembly, or game-derived translation included in the repository.

Add separate, opt-in UC_PC_CAR_TIRE_LOD=pilot-b, only in
traffic-a-all for type 48 with selected body/tire 0/2, both
closest buckets and no forced overrides. Require cap 2..4,
both actual tire slots bound at B and C, exact observed B/C
hashes, and different B/C solid pointers within each slot.
Promote only the primary tire index from 2 to 1. Otherwise
keep 2; retain all other modes, vehicles, distant bands and
body choices. The existing diagnostic continues to sample before
the tire promotion. Dedicated bounded UC_CAR_TIRE records log
selected, cap and status (promoted, cap-rejected, model-rejected),
once per outcome. These report the early primary selection,
not actual drawing of each wheel; downstream conditional render
paths, material correctness, and visual fidelity remain untested.

Validation: exact baseline header matched GitHub. All four C++
suites (test_pc_car_lod, test_pc_car_lod_all,
test_pc_car_slot_trace, test_pc_car_tire_pilot) compiled and
passed under Clang C++17 -Wall -Wextra -Werror -O1 -g
-fsanitize=address,undefined -fno-sanitize-recover=all.
New test ran with pilot-b, original, garbage and unset values.
Checks cap rejection, exact slot/hash requirements, solid
aliasing, invalid/missing models, excluded type/mode, original
distant and forced selections, and enabled/disabled promotion.
Tested header blob 1a0c66c7f4a67c760b317cd8c677bddcea87c610;
test blob 48c6da569db9d13dc053f7ec59f11d8728b7eb13.
No generated shard or integrated Windows executable compiled here.
First runtime experiment is intentionally B only on the SUV; A
tires and other types remain unchanged. Public pre-alpha untouched.

## Owner Windows result: type 48 B tire pilot (2026-12-05)

Owner runtime trace following 4603a61ccba50cbd4604ee7721cb2b5bd89b62a5
at x3 internal resolution confirms UC_CAR_TIRE type=48 selected=1
cap=3 status=promoted, followed by type=48 body=0 tire=1,
range=0:4/0:4, bound_A=8 bound_B=7 bound_C=7 valid=1.
Both exact tire hash/solid guards and the cap check passed. The
same type retains 4/4 and 3/3 distant body/tire choices. Types
47, 50, 51 and 63 retain nearest body/tire 0/2; type 62 is
observed at 4/4 only in this supplied trace. Type 72 stays excluded.
No GX unknown-command error appears. This confirms early primary
selection, not the actual per-wheel draw outcome or visual fidelity.
The later rear-wheel minimum-index special case must be considered
separately before selecting A tires, since index 0 equals the
widened minimum. Keep the B pilot as a control. No FPS, memory
pressure, matched visuals or prolonged streaming data supplied.
No executable changes in this documentation update.

## Type 48 A tire pilot, original rear policy retained

Re-examined the pinned owner DOL (SHA256 confirmed again) at the
rear-wheel branches 803D625C..803D62AC and 803D6478..803D64C8.
When additional original conditions pass, the primary tire index
equals the range minimum, a distance helper/threshold test passes
and min+1 is within the range, the original code substitutes a
pointer to slot 85 at min+1 for that wheel. The primary index is
not changed by this substitution; the wheel pointer is restored
from the primary index before the next rear wheel. With min=0,
the substitute tier is B. Preserve these original branches rather
than force all wheels to A. Their actual per-wheel outcomes remain
unmeasured. Material setup and auxiliary paths are not proven safe
merely by a bound solid address.

New opt-in UC_PC_CAR_TIRE_LOD=pilot-a, limited to type 48 under
traffic-a-all, both nearest unforced buckets, original incoming
indices 0/0, and reconstructed body/tire 0/2. Keep the existing B
pilot intact. First require the verified B pilot's cap and exact
B/C guards; then require both slots 84 and 85 to have exact A/B/C
hashes, bound solids and pairwise distinct solid addresses. Select
A if all pass, otherwise B if valid, otherwise C. Do not patch
the original rear-wheel downgrade, distance thresholds or any
additional game code. Log the early decision once per outcome as
UC_CAR_TIRE_A type=48 selected=0 cap=3 rear_policy=original
status=promoted (cap is an observed value, not required to be 3).
Fallbacks log selected=1 or 2 and fallback-b or fallback-c.
This does not prove that all four actual draw calls use A.

Validation: all five C++ suites compiled with Clang C++17
-Wall -Wextra -Werror -O1 -g -fsanitize=address,undefined
-fno-sanitize-recover=all and passed. New A suite ran with pilot-a,
pilot-b, original, garbage and unset. Tests cover cap/range,
hash and solid alias rejection, missing A and B fallback,
original distance bands, override and non-target handling.
Exact tested blobs: pc_car_lod.h
60de20342d785e801a1b09f1eb47fefc96336d80;
test_pc_car_tire_a.cpp bdf8f0e184cd8535424199449d236a8751994a1c.
No full integrated build or actual A tire rendering tested here.
Use pilot-b as the Windows control. Compare front and rear wheels
visually at rest and speed, during steering and streaming, before
any wider rollout. No changes to public release.

## Owner Windows result: type 48 A tire pilot (2026-12-05)

Owner runtime trace following a9a25c77ed3f630c6209b877826de2b544d20133
at x3 internal resolution (1920x1584) reports
UC_CAR_TIRE_A type=48 selected=0 cap=3 rear_policy=original
status=promoted, followed by type=48 body=0 tire=0,
range=0:4/0:4, bound_A=8 bound_B=7 bound_C=7 valid=1.
This verifies execution of the A promotion path, including the
B/C fallback prerequisites and A/B/C exact hash and distinct
solid-pointer guards. All six observed traffic types select A
bodies in the nearest band. The five non-pilot types retain C
primary tires. All six report distant 4/4 and 3/3 choices.
Type 72 remains excluded. No GX unknown-command or tire rejection
messages appear in the supplied run.

Primary tire selection is verified, not individual wheel draw
outcomes. The original rear-wheel substitution remains intact
and may select B under its original conditions. No matched
visuals, frame timings, guest pool measurements or extended
streaming test were provided. Next: verify visual correctness,
then expand to the other archive-confirmed tire sets with exact
per-type hashes and separate opt-in mode. Type 50 still needs
its wheel identity correlated with the original archive/runtime.
Retain existing pilots and original tire mode as controls.
This documentation update changes no executable code.

## Five-type A tire expansion (opt-in)

Add UC_PC_CAR_TIRE_LOD=known-a, retaining pilot-a, pilot-b and
original tire behavior. Under traffic-a-all the same nearest
unforced 0/0 input and reconstructed 0/2 output guards apply.
Reuse the existing cap and both-slot checks with a per-type exact
model hash base (B=base+1, C=base+2):

| Type | Geometry directory | Tire A hash |
| --- | --- | --- |
| 47 | TRAFHA | 89EAF957 |
| 48 | TRAFSUVA | 751E2F6D |
| 51 | TRAF4DSEDA | 94E75B43 |
| 62 | TRAFVANB | 1C089175 |
| 63 | TRAFTAXI | 4B3161A4 |

All 15 model names and hashes were reverified against the owner
private CARS.7z and prior runtime slot records. Both slot 84 and
85 must pass; select A only with valid distinct A/B/C solids,
otherwise B if its guard passes, otherwise C. Original rear
wheel logic, other modes, distance bands and debug overrides
remain unchanged. No range expansion or new game-code hooks.
UC_CAR_TIRE_KNOWN logs at most one record per type/outcome.
Type 50 remains at C tires because its exact model identity has
not been correlated. In known-a mode it automatically emits the
existing bounded UC_CAR_SLOT trace when the near-band guard passes,
even if the separate trace flag is off. No blind promotion.
The source-only public pre-alpha remains unchanged.

Validation: exact baseline header matched GitHub. All six C++
suites compiled and passed locally using Clang C++17 -Wall -Wextra
-Werror -O1 -g -fsanitize=address,undefined
-fno-sanitize-recover=all. New test_pc_car_tire_known.cpp exercised
IDs 0..99, the five exact target hash sets, A/B/C fallback, invalid
addresses/ranges/caps, missing and aliased models, original far
bands and explicit tire override. Ran known-a, original, garbage
and unset flag; original A pilot rerun with pilot-a, pilot-b,
original and garbage. In the new synthetic fixture type 50 emitted
slot traces while retaining C; all five targets emitted all three
expected selection outcomes. Tested blobs:
pc_car_lod.h 4cfee7e1de492b8f53ce95a4a349457941385e93;
test_pc_car_tire_known.cpp e3b1e7da37c289816da6b89c3efacaf4fdaf535d.
No original generated shards or integrated Windows executable
compiled here. Owner retest: run known-a with traffic-a-all,
capture UC_CAR_TIRE_KNOWN records and type 50 slots 84/85.
Actual per-wheel rendering, material correctness, performance,
long-duration stability and guest memory pressure remain unverified.
Custom soundtrack proposal remains separate; no audio changes.

## Owner Windows result and sixth tire identity (2026-12-05)

Owner trace at x3 internal resolution following c612697 confirms
known-a promotions (selected=0, cap=3) for 47, 48, 51 and 63.
These include three new runtime targets and the earlier SUV pilot.
Type 62 was seen at distant 4/4 and 3/3 only, so near tire
promotion remains unverified. Type 50 retains nearest 0/2 as
intended and both slots 84/85 report state 3/3/3 with hashes
6F765077/6F765078/6F765079. No GX unknown-command appears.

Reopened owner-private CARS.7z and scanned traffic GEOMETRY.BIN
entries with libarchive and the existing uppercase seed-FFFFFFFF
multiply-33 hash recurrence. All 13 distinct nonshared type-50
hashes match TRAFFICCOUP/GEOMETRY.BIN (base, body, front window,
front tire A/B/C and driver C). Exact tire names are
TRAFFICCOUP_KIT00_FRONT_TIRE_A/B/C. Add 50 to the known-a
allowlist with A hash 6F765077. Remove the now-obsolete automatic
type-50 sample; explicit UC_PC_CAR_SLOT_TRACE=1 remains available.
No changes to guards, body selection, rear-wheel policy or
original/pilot modes. No additional range expansion.

All six existing C++ suites compiled with Clang C++17 -Wall
-Wextra -Werror -O1 -g -fsanitize=address,undefined
-fno-sanitize-recover=all and passed in their supported modes.
Expanded known suite tests all six exact sets and rejects the
other 94 IDs from 0..99. Each of six IDs emitted A, B and C
outcomes in the synthetic known-a fixture. B suite tested with
pilot-b, original, garbage and unset; A suite with pilot-a,
pilot-b, original, garbage and unset; known suite with known-a,
original, garbage and unset. An initial extra B-suite invocation
under pilot-a failed because its old assertion assumes that
non-B modes select C; this is a harness mode limitation, not
evidence of a new runtime regression. The dedicated A suite
passes that mode. Tested blobs: pc_car_lod.h
b8b48e424540b0f8cdc371f5053f1a2255ca0735;
test_pc_car_tire_known.cpp 3dcf74ab32bf383a0ac462687eff3148b5cf1f71.
No original generated shards or integrated Windows executable
compiled here. Next Windows known-a test should capture near
promotions for type 50 and 62, ideally all six in one run.
Actual individual wheel draws, matched visuals, performance,
guest memory and extended streaming still need validation.
No public release or audio changes.

## Recurrent startup GX stream loss (2026-12-05)

Owner trace following 7a7fe3e reports "gx: unknown command 66:
the stream is lost from here" immediately after the shader-list
message and before the HID/Logitech or any traffic initialization.
Every subsequent logged initializer has expanded=0; no eligible
traffic render or tire promotion is present. This matches the earlier
intermittent failure before the all-six tire change. This chronology
argues against the new type-50 selection being directly executed
before the failure, but does not prove a specific cause or rule out
timing effects. Do not mark types 50 or 62 validated by this run.

The development launcher previously forced UC_GX_FIFO_BULK,
UC_GX_PARSER_CACHE and UC_GX_RECORDS to 1 after inheriting the
environment. Shell overrides were therefore ineffective. Add
optional launcher -GxProfile default/no-bulk/no-parser/no-records/
reference. Default retains all prior flags; individual profiles
set only the named flag to 0; reference sets these three flags to
0, retaining snapshots, EFB gather, GL cache and all frontend
settings. Checked the actual gx_records.cmake and gx_parser.cmake:
each of these three runtime gates requires its value to equal "1".
UC_LAUNCH_GX prints the actual child-process switches and inherited
LOD modes before process start. No config, guest translation,
runtime executable, or public release changes. Reference is a
three-switch control, not a fully unmodified upstream renderer.

Source-checked the launcher change against exact baseline and
verified the three individual mappings and placement after the
default assignments. PowerShell/WinForms is unavailable in this
Linux environment, so actual Windows parsing/launch is untested.
Test the same built 7a7fe3e executable and same x3 settings with
-GxProfile no-bulk first, compare default across repeated cold
launches; if still failing test reference, then isolate parser and
records separately. Repeat with original body/tire modes as a
negative control if needed. No one successful launch establishes
a fix for an intermittent error. Record profile, first GX error,
whether frontend appears, and attempt counts. Do not delete NAND
or shader cache, and do not force unknown GX opcodes to be skipped.

## Subsequent successful startup and coupe A tires (2026-12-05)

Owner supplied a successful Windows gameplay trace after the
d552c58 diagnostic-launcher update, following the no-bulk test
instructions. The excerpt omits UC_LAUNCH_GX, so the actual
child-process profile is not independently confirmed. No GX
unknown-command appears in the supplied startup and gameplay
excerpt. This is one successful run, not evidence that disabling
bulk FIFO definitively fixes the intermittent desynchronization.

Five near-band promotions (47,48,50,51,63) report selected=0,
cap=3, rear_policy=original, status=promoted, and body=0 tire=0
with valid=1 and range=0:4/0:4. Type 50 now passes its exact
model and solid-pointer guards in Windows gameplay. Type 62
initialized with expanded=1 but no near tire sample is present.
All six types have previously validated body A selection;
cumulative Windows primary tire A coverage is now 5/6.
The other five sampled types retain distant 4/4 and 3/3 choices.
Type 72 remains excluded. No matched visuals, per-wheel draw
verification, frame timings or extended streaming data supplied.

Repeat the same launch profile across several cold starts and
collect the missing type-62 promotion. Include UC_LAUNCH_GX
in the log to confirm the actual profile. Preserve the normal
launcher defaults until a controlled comparison justifies a
change. No executable changes in this documentation update.

## Independent GX failure context and nontraffic vehicle survey

Reopened owner Drive WiiKit ZIP (revision comment a60fb598e1e1482be8e674187b088bc5a81cd4f4).
Original gx.cpp SHA256 matches gx_fastpath.cmake:
41ab3aaa4414cb10b79f7cc9e5c9e12f3ed61d16ce3e095269e3d7216eac588a.
The original parser sets desync on an unknown opcode and later feed
returns immediately. The first log alone cannot locate a malformed
FIFO or display-list boundary. No cause established. New optional
CMake UC_GX_DESYNC_TRACE=ON (inside existing GX_FASTPATH) and runtime
UC_GX_DESYNC_TRACE=1 report source, logical FIFO offset or display-list
address and offset, previous completed parsed opcode and length,
remaining bytes, FIFO registers, CP control, held bursts, frame,
guest LR and VCD registers on first failure. Parser-cache padding
skips may omit zero runs from previous-command context. FIFO offset
counts consumed bytes, not a physical FIFO address; LR is the active
guest caller, not proof of the offending producer. No raw bytes or
game assets dumped. No recovery, unknown-opcode skipping, or changes
to FIFO semantics. Defaults unchanged.

The actual diagnostic-patched pinned GX source was generated with
an isolated CMake target and compiled with Clang 17 C++20. Linked
test_gx_desync.cpp against the actual translation unit and upstream
gxtex.cpp with -O1 -g -fsanitize=address,undefined
-fno-sanitize-recover=all -ffunction-sections -fdata-sections
-Wl,--gc-sections. Tested runtime trace 1 and 0: a CP command split
across two inputs, invalid FIFO opcode, no repeated logging after
desync, and a synthetic display list with a valid BP write followed
by invalid opcode. Both passed. The isolated test has no renderer,
does not exercise the complete combined optimization build, and
does not reproduce the real intermittent failure.

Add UC_PC_CAR_AI_TRACE=1 to the existing vehicle research hook,
independent of the LOD mode (including original). Before any
selection change, sample usages 1..3, valid IDs and body/tire
indices 0..4, deduplicated by type/usage/body/tire, at most 128
samples per process. Report UC_CAR_AI with original selections,
ranges, cap and regular-slot counts, plus UC_CAR_AI_WHEEL for
slots 84/85. Usage values are not verified role labels. No
opponent/police promotions or guest writes added by the survey.
Keep the existing fingerprint and unique anchor checks. Existing
traffic policies and normal default unchanged. Seven helper suites
compiled and passed with Clang C++17 -Wall -Wextra -Werror -O1 -g
-fsanitize=address,undefined -fno-sanitize-recover=all. Six existing
suites ran in their intended modes; new test checks eligibility,
deduplication, separate body/tire keys, bounds, 128-sample limit,
no writes, and runtime flag 1/0/unset. Tested blob IDs:
pc_car_lod.h c622bb4b08a91ffc300dd01119c2ac6a0c095cd6;
test_pc_car_ai_trace.cpp 06395ca2f886f65cb8d48157762f94fc2cc211e1;
gx_desync.cmake 19316880c91c51320a459df00891ee41290c0a43;
test_gx_desync.cpp 1733c4d6b7b35540373222c515eae047393ace7e.
No integrated Windows link, original generated car shard compile,
or actual opponent/police draw validation here.

Owner retest: configure existing private integrated build with
-DUC_GX_DESYNC_TRACE=ON (retain all existing cache options), build
wiiboot, set UC_GX_DESYNC_TRACE=1 and UC_PC_CAR_AI_TRACE=1, launch
with the previously successful no-bulk profile. Capture race and
pursuit samples and any UC_GX_DESYNC lines if failure recurs.
Type 62 near promotion remains pending. Repeat default/no-bulk
cold launches for a controlled comparison separately. No audio
changes or public release changes.

## Subsequent owner diagnostic-build trace (2026-12-05)

Owner supplied a successful startup/gameplay excerpt following
d418886. No GX unknown-command or UC_GX_DESYNC appears. The
UC_LAUNCH_GX line is absent, so the active launch profile cannot
be independently established. This is a second supplied successful
startup following the diagnostic-launcher instructions, not a
controlled demonstration that FIFO bulk is the root cause.

Near primary A/A selection confirmed again for types 47,50,51,63.
Types 48 and 62 are only sampled at distant LODs in this excerpt.
Cumulative primary A tire runtime coverage remains 5/6 (47,48,50,
51,63); type 62 still needs a near-band promotion. Nontraffic
initializers type 9 usage 2 class 0 range 2:4/1:4 and type 72
usage 3 class 1 range 2:3/1:3 remain unchanged. No UC_CAR_AI or
UC_CAR_AI_WHEEL samples were supplied. Initialization is not proof
of a render-hook invocation. Role mapping and actual original
nontraffic selections remain unverified. Check the built executable
for diagnostic format strings, verify the inherited runtime flags,
and obtain race/pursuit render samples before any AI promotion.
No executable changes; no new performance or visual claim.

## All-six traffic A primary selection and first AI survey (2026-12-05)

Owner confirms both AI and GX desync diagnostic format strings
are present in the Windows executable, and shell flags
UC_PC_CAR_AI_TRACE=1, UC_GX_DESYNC_TRACE=1, traffic-a-all and
known-a. Successful x3 run reports all six traffic IDs
47,48,50,51,62,63 with UC_CAR_TIRE_KNOWN selected=0 cap=3
rear_policy=original status=promoted and nearest body/tire 0/0
range=0:4/0:4 valid=1. Distant 3/3 and 4/4 observed for all
six in this excerpt. This completes six-of-six primary selection
coverage in a single session. It does not establish per-wheel
draw fidelity, long-duration performance or memory safety.
No GX unknown-command appears; launcher profile line absent.
The startup fault is still not conclusively resolved.

Read-only AI render survey:

| Type | Usage | Init class | Primary/alternate ranges | Observed body/tire | Bound A/B/C | Both wheel C hashes |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | 2 | 0 | 2:4/1:4 | 2/2,3/3 | 0/0/41 | 320F63BC |
| 9 | 2 | 0 | 2:4/1:4 | 2/2 | 0/0/37 | 269D5774 |
| 18 | 2 | 0 | 2:4/1:4 | 2/2,3/3,4/4 | 0/0/39 | 07D00144 |
| 72 | 3 | 1 | 2:3/1:3 | 2/2,3/3 | 0/0/19 | 53AE367A |

All records valid=1 and cap=3; wheel states 0/0/3 for slots
84 and 85. No nontraffic expansion occurred. Usage/class role
mapping is not proven by a numeric identifier alone. The alternate
minimum already equals B but primary slots have no A/B resident
models. A promotion alone cannot fix missing residency. Do not
reuse traffic range guards (which assume symmetric ranges) for AI.

Re-scanned the owner-private CARS.7z geometry entries using
libarchive, uppercase model names and the seed-FFFFFFFF multiply-33
hash recurrence. Exact three-tier wheel matches:

| Type | Original asset family | Archive | A/B/C hashes |
| --- | --- | --- | --- |
| 4 | ADR_STYLE05_19_25 | WHEELS2/GEOMETRY.BIN | 320F63BA/320F63BB/320F63BC |
| 9 | LOWENHART_STYLE01_18_25 | WHEELS3/GEOMETRY.BIN | 269D5772/269D5773/269D5774 |
| 18 | RACINGHART_STYLE03_17_25 | WHEELS3/GEOMETRY.BIN | 07D00142/07D00143/07D00144 |

Nine exact hashes matched named assets, not guessed hashes alone.
Type 72 C hash and its two consecutive candidate A/B hashes
were not matched by this archive scan; no absence claim about
the complete original disc. Usage-2 models use wheel families
rather than the fixed traffic tire names, so keep tire C for
an initial body-only B experiment. Inspect original range choice
and resource loading first; preserve primary/alternate maxima
and original thresholds. Nontraffic part counts are materially
larger, making guest pool pressure a priority. No new executable
code or public release changes in this evidence update.

## User-facing vehicle detail preset (2026-12-05)

Owner requested two settings only: Default and High Quality.
Add startup INI vehicle_detail=default/high, missing key defaults
to original. Native mode reads the loaded host settings on first
use: high maps to traffic-a-all plus known-a for the six validated
traffic types. No player, usage-2 or usage-3 expansion is enabled
by this preset yet. Original distance thresholds, existing A/B/C
fallbacks and rear policy are preserved. Explicit environment
variables take precedence for direct development launches; unknown
values retain the existing original/off behavior. The preset is
startup-only (no live model reallocation).

The development launcher shows exactly Default and High Quality,
saves the mapped INI values through the existing atomic save,
and removes inherited body/tire research switches from its child
environment in normal launches. -LodResearch preserves explicit
research values; missing switches default to original in that
mode. UC_LAUNCH_LOD reports the saved choice and research flag.
Diagnostic GX profiles and AI trace flags are independent.
Existing INI files without the setting are supported. Rebuild
the executable before launching the new launcher: the old parser
rejects this new key. For reverting to an old executable remove
only the vehicle_detail line from the private INI (or use its
pre-change launcher backup). No public release change.

Validation: exact baseline headers matched repository blob IDs.
New two-translation-unit config/policy test under Clang C++17
-Wall -Wextra -Werror -O1 -g -fsanitize=address,undefined
-fno-sanitize-recover=all passed 90 combinations (default/high/
missing config x five body overrides x six tire overrides),
including malformed/duplicate key rejection and old config
compatibility. All seven existing vehicle regression suites
compiled and passed in their intended modes. Tested blobs:
pc_settings.h beb8e8406a07b650607ee42db95449c0bba323c2;
pc_car_lod.h 91d4ef8a4125439c56ac09be54df417908fe7b01;
test_pc_vehicle_detail.cpp accea7a08dda2352b9196962f74accff380e3469;
test_pc_vehicle_detail_policy.cpp de68a392a12cf8a2cd328e036956093cc879ddcf.
Launcher changes source-checked only; no PowerShell/WinForms
execution or integrated Windows build here. In-game F1 live
graphics menu not changed. AI B pilot and GX fault diagnosis
remain separate research tasks; no audio changes.

## Subsequent High Quality behavior and opponent variation (2026-12-05)

Owner supplied a successful x3 gameplay trace after the vehicle
detail setting change. All six traffic types 47,48,50,51,62,63
again report selected=0 cap=3 status=promoted and nearest
body/tire 0/0, range 0:4/0:4, valid=1. All six also report
distant 3/3 and 4/4. No GX unknown-command appears. Launch
profile, UC_LAUNCH_LOD and effective INI are absent from this
excerpt, so it confirms High Quality behavior, but cannot
independently distinguish the native INI path from research
environment overrides. Default preset Windows control pending.

New nontraffic survey (all valid=1, cap=3, wheel states 0/0/3
in both slots 84 and 85):

| Type | Usage | Class | Ranges | Bound A/B/C | Wheel C hash | Observed body/tire |
| --- | --- | --- | --- | --- | --- | --- |
| 18 | 2 | 0 | 2:4/1:4 | 0/0/33 | 4BBC2D6C | 2/2,3/3,4/4 |
| 22 | 2 | 0 | 2:4/1:4 | 0/0/33 | 72B40F59 | 2/2,3/3,4/4 |
| 30 | 2 | 0 | 2:4/1:4 | 0/0/42 | 9888469E | 2/2,3/3,4/4 |
| 72 | 3 | 1 | 2:3/1:3 | 0/0/19 | 53AE367A | 2/2,3/3 |

Type 18 previously had C count 39 and wheel C hash 07D00144.
Different wheel identities and part counts across sessions prove
that a type-only static wheel allowlist is insufficient for
opponents; customization is a plausible explanation, not proven.
Keep C wheels for initial body-only B pilot and validate actual
per-instance bound parts. Usage-2 ranges remain consistent.
No nontraffic geometry expansion was performed. No new asset
scan, executable change, per-wheel fidelity or performance claim.
The missing dsp_coef.bin message explicitly reports linear
resampling fallback; it is separate from LOD behavior and does
not by itself establish an audio failure. Soundtrack work remains
in the consolidated soundtrack plan.

## Single-type usage-2 B body pilot (2026-12-05)

Experimental UC_PC_CAR_LOD=ai-b-pilot, separate from both
user presets and traffic modes. Target type 18, usage 2, class
0 and exact original 2:4/1:4. Only primary minimum changes to
1 before loading, retaining the already-B alternate minimum
and both maxima. No tire hash tied to vehicle ID. Type 18
was observed with two distinct configured part/wheel sets.

Rechecked local original DOL SHA256
16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4
and the existing Render disassembly. Eight direct reads of
car+0x6ccc occur at 803D4448, 803D44F0, 803D58EC, 803D625C,
803D6284, 803D6478, 803D64A0 and 803D657C. In addition to
threshold/selection, these govern wheel setup, rear-wheel
minimum comparisons and substitutions, and an auxiliary
base model lookup. Simply lowering the minimum would alter
these paths. For exact widened usage-2 type-18 configuration
with runtime min/max 1/4, substitute effective minimum C
at all eight direct reads in the fingerprinted Render.
Check exact generated anchor counts (r0 twice, r3 five
times, r4 once); fail configure rather than bypass mismatch.
Other modes retain their existing minimum behavior, including
the preexisting traffic threshold-only substitution.

At existing selection hook, require original body C, nearest
body bucket, no forced indices and original tire C..E.
Require B coverage of every bound regular C model, valid
solids, distinct base/body hash AND solid pointer at slot 0
or 23, and original C wheels bound in slots 84/85. Only
promote body to B, otherwise retain C. Never change primary
tire selection; original effective min inside Render preserves
the rear-wheel branch's original C/D selection. No claim that
other functions reading the stored minimum are unchanged.
UC_CAR_AI_B reports promoted/fallback body, original tire,
coverage, validity, body distinction and C wheel presence.
The preselection UC_CAR_AI survey still reports original
indices (including new resident B counts).

Local Clang C++17 ASan/UBSan tests with -Wall -Wextra -Werror
-O1 -g -fno-sanitize-recover=all: new pilot suite passed with
flag enabled and unset, 2400 type/usage/class combinations,
exact write/idempotence, no render writes, missing/aliased
geometry, invalid pointers, range mismatch, preserved wheels,
distant choices and debug overrides. Seven earlier vehicle
suites passed in intended modes; config/policy test passed
default and high. An initial all-traffic suite invocation
omitted its required traffic-a-all environment flag and
failed that assertion; rerun with the flag passed.
Tested blobs pc_car_lod.h 7d1fb6091fa40185a8ae147e520dbcba30789d5f
and test_pc_car_ai_b.cpp 653fb70c09c641a1f6abe3ef5a47addfaf95eebd.
CMake integration source-reviewed, not generated/compiled
against original translated shards here. Full Windows build
and actual asset residency, loader behavior, auxiliary paths,
individual wheel rendering, visual quality and guest memory
pressure remain unverified. Fail closed on fingerprint/anchor
mismatch. Start a race with type 18, use -LodResearch, set
UC_PC_CAR_LOD=ai-b-pilot, UC_PC_CAR_TIRE_LOD=original,
UC_PC_CAR_AI_TRACE=1, launch no-bulk. Other traffic/opponents
and police remain original in this isolation run. Do not
enable in High Quality until verified. No public release,
audio or config changes.

## First owner pilot isolation run (2026-12-05)

Owner supplied successful x3 gameplay after the type-18 B pilot
build instructions. No GX unknown opcode appears. No type 18
initializer/render or UC_CAR_AI_B record appears, so the positive
pilot path remains untested. Other observed usage-2 types 4,9,
26,30 keep original 2:4/1:4 initial ranges, expanded=0. Near
samples for 4,26,30 have body/tire 2/2, cap=3 and valid=1,
bound A/B/C respectively 0/0/35, 0/0/41, 0/0/34, both C wheels
BD6DE84C, 00AE0939, AF34B142. Type 30 also sampled 3/3.
These are additional negative-control observations, not proof
of active pilot flags or restored B residency. Repeat the race
that previously spawned type 18; no rebuild required.

New observed traffic IDs 42,45,49 (usage 4/class 2) have
original symmetric 2:4/2:4, expanded=0, near 2/2 and bound
A/B/C respectively 0/0/7, 0/0/4, 0/0/7, valid=1. Type 48
also stays original as intended for isolation. Previous 6/6
coverage refers specifically to the six whitelisted traffic
types, not all traffic in the game. At least nine traffic IDs
are now directly observed. Audit other district/race traffic
and match original assets before extending the preset. No
new runtime code, asset scan, or release changes.

## Positive type-18 B body Windows pilot (2026-12-05)

Owner supplied a race trace with type 18 usage 2 class 0.
Two initializers report expanded=1 from 2:4/1:4. The
preselection survey reports live range 1:4/1:4, body/tire
2/2, cap=3, bound A/B/C 0/35/33 and valid=1. Both wheel
slots 84/85 report state 0/3/3 and hashes
00000000/601D9FB7/601D9FB8. This is a third observed
type-18 configured wheel identity; do not hardcode a type-only
wheel hash for these opponents.

Exact positive guard record:
UC_CAR_AI_B type=18 body=1 tire=2 bound_B=35 bound_C=33 missing=0 valid=1 body_distinct=1 wheels_C=1

The additional B residency and primary near selection are
confirmed in the Windows render hook, with all bound regular
C slots covered by B and original primary tire index C.
A subsequent preselection sample reports original 3/3,
with the same B/C counts and wheel identities. The helper
preserves that distant choice. This is not a matched pixel
comparison, proof of individual wheel draws, full race
completion, memory headroom or prolonged streaming stability.
Types 9 and 22 remain at 2:4/1:4, expanded=0 and near 2/2
with no B residency. Their C counts are 37 and 33; wheel
C hashes 6EE088B6 and AC58BC78 respectively. No GX unknown
command appears in this gameplay excerpt, but it does not
include startup or the launcher profile.

Additional traffic ID 52 usage 4/class 2 has original
2:4/2:4, expanded=0, bound A/B/C 0/0/6 valid=1 and
observed 2/2,3/3,4/4. At least ten distinct traffic IDs
are now directly observed; the six-type A preset is not
the complete fleet. Keep normal presets unchanged until
further checks. Next candidate is a bounded multi-type
B-body research mode for previously observed usage-2
configurations, retaining per-instance coverage checks
and C primary wheels. Collect visuals and memory evidence
before adding the pilot to High Quality; identify additional
traffic assets separately. No executable changes in this
evidence update.

## Six-type opponent B body experiment (2026-12-05)

Introduce explicit research mode UC_PC_CAR_LOD=ai-b-known,
covering usage-2 class-0 types 4,9,18,22,26,30 observed in
owner races with exact initial 2:4/1:4. Existing ai-b-pilot
still targets only type 18. Do not broaden to unobserved
IDs or usage 3. As before, only primary minimum becomes B,
and existing eight fingerprinted Render reads retain
effective C minimum for the exact widened runtime range.
No generated hook changes in this commit. Near body B
requires actual configured B coverage, distinct base/body
solids and original bound C wheels; retain all original
primary tire indices and distant choices. Fallback does not
undo extra residency, so guest memory headroom still needs
testing. Separate per-type promotion/fallback logs limited
to two records per whitelisted type, with actual ID rather
than the prior hardcoded 18. No fixed opponent wheel hashes.

Actual local Clang C++17 -Wall -Wextra -Werror -O1 -g
ASan/UBSan -fno-sanitize-recover=all: new test passed
with ai-b-known and unset, each checking 2400 type/usage/
class combinations, exact one-write/idempotence, 6 eligible,
94 excluded IDs, render-mode isolation, original effective
minimum, distant/forced choices, missing or aliased models,
wheel absence, range mismatch, changed configured hashes
and no render writes. Six promoted and six fallback log
records in the enabled test. All eight earlier vehicle
suites rebuilt and passed in intended modes; two-TU settings
test passed with high/default and overrides unset. Exact
tested blob IDs: pc_car_lod.h
9999fc6477697a454cb51cb595882c568df3c427;
test_pc_car_ai_b_known.cpp
2fdef4e8b0607a530c1ef02d2e5f06fe2c5639c4.
No integrated Windows build here. Type 18 alone has prior
positive Windows pilot evidence; the other five and joint
residency remain pending. Test several races using
-LodResearch, ai-b-known, original tire mode, AI trace and
no-bulk. Collect UC_CAR_AI_B per type, observe race completion,
visuals and memory behavior. Default and High Quality preset
mapping unchanged; traffic remains original in this isolation
mode. No public release, audio or extra traffic changes.

## Multi-opponent Windows evidence (2026-12-05)

Owner log after 657392b confirms five of six targeted usage-2
types promoted in multiple race segments. All live ranges
1:4/1:4, original preselection 2/2, cap=3, A count zero,
valid=1, wheel states 0/3/3 in slots 84 and 85.
Postselection UC_CAR_AI_B reports body=1 tire=2 missing=0
valid=1 body_distinct=1 wheels_C=1 for all five:

| Type | B/C counts | Both wheel B/C hashes |
| --- | --- | --- |
| 4 | 37/35 | A8BBF2EE/A8BBF2EF |
| 9 | 46/44 | F52940D0/F52940D1 |
| 18 | 41/39 | 44DB0845/44DB0846 |
| 22 | 42/40 | C407E8DE/C407E8DF |
| 30 | 37/35 | 48D67F28/48D67F29 |

Type 26 not sampled; type 37 newly observed usage 2/class 0
with original 2:4/1:4 and expanded=0. Traffic remains
original as intended for isolation. Type 4 also reports
original distant preselection 3/3. No GX unknown opcode
in supplied log. Five-of-six selection evidence is sufficient
to proceed with bounded next research, not full fleet or
release acceptance. No measured memory headroom, matched
visual comparison, timing data or explicit race completion.
No new code, preset or public release changes.

## Separate police B and opponent A pilots (2026-12-05)

Owner's additional pursuit log after 657392b confirms type
72 usage 3 class 1 remains original 2:3/1:3 with 19 bound
C models, no A/B, both C wheels 53AE367A and near 2/2,
distant 3/3. Repeated initializations do not imply unique
simultaneously resident vehicles. Type 26 still pending.
Owner reports difficulty encountering specific vehicles.
Stop requiring deliberate type hunting; collect natural
gameplay evidence. Future deterministic showcase/test
harness is proposed, not implemented.

Two independent opt-in modes, normal presets unchanged:
- police-b-pilot: only type 72/usage 3/class 1, exact
  2:3/1:3 -> 1:3/1:3. Reuse complete B coverage and
  distinct base/body and C wheel guards. Reject tire E
  for this target; preserve original C/D tire choices.
- ai-a-pilot: only type 18/usage 2/class 0, exact
  2:4/1:4 -> 0:4/1:4. Primary minimum only; alternate
  stays B to limit changes. Require established B guard,
  A coverage of both B and C, and one genuinely distinct
  base/body A hash and solid compared with both B/C.
  Fallback to B if A fails, C if B fails. Primary tires
  unchanged. UC_CAR_AI_A reports final body/tire, bound
  counts, A/B and A/C missing counts and A validity/
  distinction; body is authoritative for fallback.
Existing eight fingerprinted Render minimum reads
preserve effective C for exact widened ranges in both
modes. CMake hooks unchanged. No promise of unchanged
behavior in other functions reading stored minimum.
Neither mode promotes wheels, expands other traffic,
or changes public releases. All original debug override
and distant-selection guards retained.

Local Clang C++17 -Wall -Wextra -Werror -O1 -g
ASan/UBSan -fno-sanitize-recover=all: new suite passed
with ai-a-pilot, police-b-pilot and unset. Each process
tests 9600 eligibility combinations (4800 per mode),
two eligible configurations, primary-only/idempotent
writes, mode/range isolation, A/B/C fallback, alias
and missing part rejection, wheel preservation, distant
choices, forced indices and no selection writes.
Nine prior vehicle suites rebuilt and passed in intended
modes; two-TU settings test passed default/high. Tested
blobs pc_car_lod.h 9f96cdc27788e1e54bbf087a742894a24797390f
and test_pc_car_ai_pilots.cpp 7d66f9c1350ee6b38118c134385dde04d9e58755.
No integrated Windows build or actual new model residency
here. Police wheel hashes remain unidentified in archive.
A residency may fail because alternate min remains B;
do not infer availability from synthetic slots. Extra
residency, memory pressure and actual visual fidelity
remain open. Test police-b-pilot first during an ordinary
pursuit, then ai-a-pilot during ordinary races as convenient.
Use -LodResearch, original tire mode, AI trace, no-bulk.
No new audio work in this change.

## All six targeted opponent B selections verified (2026-12-05)

Owner's final ai-b-known race log confirms previously missing
type 26 usage 2/class 0, expanded=1, live range 1:4/1:4,
preselection 2/2 cap=3 bound A/B/C 0/36/34 valid=1.
Both wheel slots 84/85 state 0/3/3, B/C hashes
C8513477/C8513478. Exact promotion:
UC_CAR_AI_B type=26 body=1 tire=2 bound_B=36 bound_C=34 missing=0 valid=1 body_distinct=1 wheels_C=1

Together with previous evidence this completes 6/6 targeted
usage-2 IDs (4,9,18,22,26,30) for B residency and near
selection across sessions. Type 30 repeats successful 37/35
B/C counts with another wheel pair 3AD98280/3AD98281.
No missing parts in sampled promotions. No GX unknown opcode
in supplied excerpt. This does not establish full fleet support,
matched visual fidelity, memory headroom or race completion.

Additional usage-2 class-0 original 2:4/1:4 IDs:
37 (previously observed initializer, now near 2/2, 37 C models,
wheel C F61A7533); 3 (44 C, D072AB70); 13 (35 C, 890EE2BD);
31 (42 C, 9A999C11); 12 (initializer only). All expanded=0.
For 3/13/31 distant 3/3 also observed; near cap=3, valid=1,
A/B absent and both wheel C slots bound. At least eleven
usage-2 IDs observed overall. No expansion of new IDs yet.
No confirmed car-name mapping for ID 26; wheel hashes identify
configured wheels rather than car names. Continue police B
pilot with existing executable; no rebuild for this evidence
update. No code, preset or release changes.

## Police B pilot Windows residency and guarded fallback (2026-12-05)

Owner pursuit log confirms type 72 usage 3/class 1 initial
2:3/1:3 expanded=1, live 1:3/1:3, cap=3, bound A/B/C
0/19/19, valid=1, near 2/2 and distant 3/3 preselection.
Both wheel slots 84/85 state 0/3/3 with B/C hashes
53AE3679/53AE367A. Exact selection:
UC_CAR_AI_B type=72 body=2 tire=2 bound_B=19 bound_C=19 missing=0 valid=1 body_distinct=0 wheels_C=1

Residency and coverage succeeded; actual body B promotion
did NOT occur. The base/body distinction guard rejected it.
Cannot infer whether all B/C geometry aliases or distinct
geometry exists outside slots 0/23. Inspect per-slot hashes
and solid equality, excluding wheel-only differences when
assessing body quality, and match private original geometry
before changing the guard. Do not blindly force B.

New usage-3 baseline IDs, original 2:3/1:3, cap=3,
bound A/B zero, valid=1, both C wheels state 3:
74 C count 18 hash 6A6BCE4A; 76 C count 21 hash 6CF6FEEB;
77 C count 17 hash F85EABBF; 78 C count 15 hash BDF79F0B;
79 C count 19 hash C1F50F8D. All have observed near 2/2,
74/76/78/79 also distant 3/3. Type 71 usage 5/class 1
initialized original 2:3/1:3 expanded=0; role unverified,
exclude from usage-3 expansion. New traffic ID 60 usage 4
class 2, original 2:4/2:4, 6 C models, observed 2/2,3/3,4/4.
Additional usage-2 initializer IDs 20 and 14, original
2:4/1:4 expanded=0, no render samples for either.
No GX unknown opcode appears in supplied log.
No changes to executable or presets; no proof of visual
fidelity, memory headroom or race/pursuit completion.

## Original police archive and damage-body slot correction (2026-12-05)

The owner-private CARS.7z contains the latter alphabetical
portion of the original CARS directory, including PLR_COP*
but not COP* AI geometry. Retrieved complementary CARS.zip
from the project Drive, SHA256
2405881d831cb531266f477f1bca8dfc7377ed7e1cc193bb72935deff2e88c0c.
Its ten COP* geometry containers contain 1069 model records.
All 1069 were reconstructed locally and decoded name hashes
matched their original index keys. The earlier failed hash
scan was therefore incomplete, not evidence that the assets
were unavailable.

Container audit: little-endian 80134000 root, 80134001
metadata, 00134003 eight-byte hash entries and 00134004
24-byte records (hash, offset, packed length, decoded length,
two trailing words). Index key sets and uniqueness matched.
Each 55441122 record wrapper contains decoded size, packed
size, decoded destination offset and relative source offset.
Large models have multiple wrappers and may store decoded
ranges out of order. Local original-free Python experiment
ported existing V10 JDLZ/V11 HUFF decode algorithms, checked
bounds and exact reconstructed decoded coverage, 80134010
model magic and uppercase seed-FFFFFFFF multiply-33 name
hash. Initial single-block assumption left large body
records unresolved; corrected multi-block reconstruction
resolved all 1069. No proprietary bytes or translated code
committed. The local exploratory decoder is not a shipped
runtime implementation.

Exact runtime C wheel hash -> original named model family,
with decoded B/C body and wheel sizes (bytes, not polygons):

| Type | Family | C wheel hash | DAMAGE0_BODY B/C | FRONT_TIRE B/C |
| --- | --- | --- | --- | --- |
| 72 | COPMIDSIZE | 53AE367A | 40380/27988 | 5588/1912 |
| 74 | COPGHOST | 6A6BCE4A | 41284/28808 | 5588/1912 |
| 76 | COPGALLARDO | 6CF6FEEB | 86624/61444 | 17832/6512 |
| 77 | COPMUSTANGGT | F85EABBF | 58884/42208 | 14404/9016 |
| 78 | COPVIPER | BDF79F0B | 75744/56044 | 5864/2404 |
| 79 | COP911GT2 | C1F50F8D | 54924/42540 | 18396/8972 |

Type 72 DAMAGE0_BODY B/C exact 4B103019/4B10301A;
DAMAGE1_BODY B/C 375204FA/375204FB, decoded 41052/28704.
Both have independently indexed distinct LOD records.
DAMAGE0_BODY 80134100 mesh container lengths A/B/C
81908/38292/25900, and FRONT_TIRE 9584/5308/1648.
Thus the observed fallback cannot establish absence of
distinct higher-detail police bodies. Sizes are not vertex
or triangle counts and do not prove runtime visual fidelity.

Pinned original DOL SHA256
16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4.
Part enumeration at file offset 0x5d2e60 has value 2 and
pointer 805D6748 to DAMAGE_BODY; ordinary BODY is slot 23.
Original Render 803D4A84..803D4AB4 calculates the regular
20-byte part stride, selected LOD times four, and
car+48c0 model table, masks pointer tags and skips bit-0
tagged model pointers. The previous base/body guard
checked 0/23, not police DAMAGE_BODY (2).

Add exact type-72 slot-2 B/C guard as an additional
distinction route, retaining original 0/23 path and
complete regular coverage and C-wheel checks. Accept
only same damage-family pair, both bound state 3,
distinct nonzero solid addresses, and neither raw model
pointer bit 0 set. No blanket acceptance of different
hashes, no tire or distance-policy changes. B residency
guard and fallback to C retained. New bounded
UC_CAR_POLICE_BODY log gives slot-2 states, actual hashes,
low pointer flags and damage_distinct alongside existing
UC_CAR_AI_B outcome. Only in existing type-72 research
mode. Other police IDs remain unmodified. No launcher,
CMake hook, public release or preset change.

Standalone new predicate test compiled and actually ran
under Clang C++17 -Wall -Wextra -Werror -O1 -g
-fsanitize=address,undefined -fno-sanitize-recover=all:
40000 combinations, exactly two accepted, plus tagged,
null and aliased pointer checks. Tested blobs
pc_police_body.h cd01f0c039b24d839ab6c13f0224a5eb3ae976b3
and test_pc_police_body.cpp b2512e2662f25e1f9f8143e933310f7c6be1c176.
Integration change source-reviewed against pinned header,
not full header regression suite or Windows build in this
turn. Actual slot-2 model binding still needs confirmation
in owner gameplay. If guard remains rejected, use the new
trace rather than forcing B. Type 26 actual car-name mapping
remains unverified; the police wheel-family mapping cannot
be generalized to customizable opponents. No need to hunt
specific vehicles; collect results naturally.

## Additional traffic A and expanded opponent B research modes (2026-12-05)

Based on WIIKIT_VEHICLE_FLEET_AUDIT.md and actual prior
render samples, not all stock inventory IDs. Rechecked
private fleet JSON model hashes and provenance. Two separate
opt-in modes, old modes and preset mapping retained:

* traffic-a-extra: only 49 TRAF4DSEDB, 52 TRAF4DSEDC,
  60 TRAFPICKUPA, usage4/class2 and exact initial 2:4/2:4
  -> 0:4/0:4. Existing six traffic types remain original in
  this isolation mode. SEMI and TRAILERA excluded. The eight
  existing fingerprinted Render minimum reads now return
  effective original C for the exact widened extra traffic
  range, including the original rear-wheel path. Do not apply
  old traffic_select reconstruction to these already-original
  indices. Preserve incoming tires, forced choices and distant
  bands. Near body A only after B succeeds; verify actual slot23
  B/C and A/B/C hashes, distinct nonzero bound solids, untagged
  drawable bodies, all 90 regular slots with no lost coverage
  or drawable lower-tier part (bit0 flag), and both bound C wheels.
  A->B->C fallback. Exact raw-name-verified body A hashes
  3650D6D6,71911077,CB19F94D (B=A+1,C=A+2). No wheel promotion.
  UC_CAR_TRAFFIC_EXTRA records final body/tire, state/hash/flags
  at slots23/84/85 once per type/outcome (at most 27 records).
* ai-b-expanded: prior six verified IDs plus 3 MUSTANGGT,
  13 CLK500,31 MAZDASPEED3,37 MUSTANGSHLBYO. Only usage2/class0
  with exact 2:4/1:4 -> 1:4/1:4. Preserve primary-only
  residency write, original effective C minimum and tire indices.
  New four IDs additionally require drawable B coverage of
  drawable C parts and a drawable distinct base/body pair.
  Prior six retain original guard. Do not claim stock hash-only
  candidates prove runtime availability. UC_CAR_AI_B now includes
  drawable_coverage (1 for legacy types without new flag check).
  IDs 12,14,20 only initialization evidence and excluded.
  ai-b-known remains six, ai-b-pilot remains type18.
Both new modes scan actual models at selection, no caching or
new CMake/generated hooks. Bound model pointers are not proof
of geometry draw or actual visual quality. As before, fallback
does not undo extra loaded models; changes outside fingerprinted
Render reads remain unverified.

Actual local tests using exact reconstructed baseline header
f561854f06f81d95ab3609d7286377c139bbe050, exact settings and
police headers. Clang C++17 -Wall -Wextra -Werror -O1 -g
-fsanitize=address,undefined -fno-sanitize-recover=all:
standalone helper 1728 index/bucket/force cases across three
traffic types plus missing/invalid/aliased models, flag rejection,
100-ID target checks. Integration test includes complete
pc_car_lod.h and exercises 24000 eligibility combinations
(25 eligible across five modes), 200 type/mode render
configurations, exact writes/idempotence, no selection writes,
fallback, force, distance, range and usage guards. Four actual
runs passed: traffic-a-extra, ai-b-expanded, unset/Default,
unset/High Quality (UC_TEST_HIGH=1). Prior standalone police
predicate 40000 cases rerun and passed. Full earlier regression
suite and integrated Windows build not run this turn.
Exact tested blobs:
pc_car_lod.h e44408d7d63f0e3a345f7bd43848e19ad062905d
pc_fleet_expansion.h 9712142d7cc70f61bce78f76cb1ef8ef2414957e
test_pc_fleet_expansion.cpp 3c49d8bc76a9178b26e94d30dd0bec744629833e
test_pc_fleet_expansion_integration.cpp a1dd511ce4815353966d865737d35e209dd86914

For owner Windows validation, rebuild once, -LodResearch,
-GxProfile no-bulk, UC_PC_CAR_TIRE_LOD=original,
UC_PC_CAR_AI_TRACE=1, UC_GX_DESYNC_TRACE=1.
Use traffic-a-extra in ordinary free roam; capture
UC_CAR_TRAFFIC_EXTRA and UC_CAR_LOD traffic lines.
Use ai-b-expanded in normal races; no deliberate target
hunting needed. Corrected police-b-pilot and ai-a-pilot
still pending earlier Windows evidence. No public release,
preset, police policy or audio change in this commit.

## Corrected police B pilot Windows selection (2026-12-05)

Owner log on the expanded fleet test build at internal x3
confirms type72 usage3/class1 original 2:3/1:3 expanded=1,
live 1:3/1:3, near 2/2 preselection and distant 3/3.
Both wheels state 0/3/3, B/C 53AE3679/53AE367A.
Exact positive result:
UC_CAR_POLICE_BODY type=72 slot=2 state=3/3 hash=4B103019/4B10301A flags=0/0 damage_distinct=1
UC_CAR_AI_B type=72 body=1 tire=2 bound_B=19 bound_C=19 missing=0 valid=1 body_distinct=1 wheels_C=1 drawable_coverage=1

Second damage-family configuration:
UC_CAR_POLICE_BODY type=72 slot=2 state=3/3 hash=375204FA/375204FB flags=0/0 damage_distinct=1
UC_CAR_AI_B type=72 body=2 tire=2 bound_B=18 bound_C=19 missing=1 valid=1 body_distinct=1 wheels_C=1 drawable_coverage=1

Both slot2 pairs match decoded private asset names
DAMAGE0_BODY and DAMAGE1_BODY respectively. First actual
police B body selection verified; second correctly rejected
for one missing regular B slot. Do not remove coverage guard.
Missing slot identity not logged; diagnose before changing policy.
For legacy type72 drawable_coverage=1 is the default value,
not evidence of an additional all-slot flag check.
New type73 COPMIDSIZEINT usage6/class1 initializer
range 0:0/1:3 expanded=0; exclude from usage3 policy.
Type74 remains original. Traffic remains original.
No GX unknown command in supplied excerpt. No visual,
performance, memory or pursuit-completion proof.
No executable changes; next owner test traffic-a-extra.

## Extra traffic A Windows validation: Sedan B and pickup (2026-12-05)

Owner traffic-a-extra log at internal x3 confirms final near
body0/tire2 and live ranges 0:4/0:4 for types49 and60.
Type49 TRAF4DSEDB bound A/B/C 7/7/7, slot23 hashes
3650D6D6/3650D6D7/3650D6D8; slots84/85 both
610E89A4/610E89A5/610E89A6.
Type60 TRAFPICKUPA bound A/B/C 6/6/6, slot23 hashes
CB19F94D/CB19F94E/CB19F94F; slots84/85 both
ACFB695B/ACFB695C/ACFB695D.
All three sampled slots per type state3/3/3 flags0/0/0.
Exact archive name/hash candidates match live bindings.
Both types also observed final distant 3/3 and 4/4.
Eight cumulative traffic IDs with Windows A-body selection
evidence; two of three new targets confirmed. Type52 not
observed, neither pass nor failure. Wheels remain selected C
near; residency is not wheel A selection proof.
Original six traffic types and police72/74 retain original
ranges and observed original selection in this isolated mode.
No GX unknown command in supplied excerpt. No visual,
performance, memory-headroom or completion measurements.
No executable changes; owner can move to ai-b-expanded
without hunting type52 or rebuilding.

## Expanded opponent B owner validation (2026-12-05)

Owner ai-b-expanded log at x3 confirms newly targeted type3
MUSTANGGT usage2/class0 original 2:4/1:4 expanded=1, live
1:4/1:4; near final body1/tire2, bound B/C 46/44,
missing=0 valid=1 body_distinct=1 wheels_C=1 drawable_coverage=1.
Both wheel slots84/85 state0/3/3 hashes AAF92784/AAF92785.
Distant preselection 3/3 and 4/4 observed. Legacy targets
18 (42/40), 9 (39/37), 30 (37/35) also selected B/C with
missing=0. Seven of ten cumulative target IDs now have
Windows B selection evidence; 13,31,37 remain unverified
in this mode. New non-target opponent observations type29
C36 and type11 C33, original ranges 2:4/1:4, no expansion.
Do not broaden eligibility solely from these observations.
No GX unknown command in supplied excerpt. No F1 debug
customization markers, A-pilot evidence, visual fidelity or
performance measurements. Documentation only.

## Combined verified-subset quality research mode (2026-12-05)

Owner prioritizes unified High Quality and separate vehicle/world
draw-distance work. Add explicit UC_PC_CAR_LOD=quality-combined,
not a new launcher option or changed persistent High Quality preset.
Routes by original RideInfo usage/type at initialization, original
traffic threshold hook, eight Render minimum reads and final select:
- traffic 47/48/50/51/62/63: existing traffic-a-all policy;
- traffic 49/60: existing traffic-a-extra policy;
- opponents 4/9/18/22/26/30: existing ai-b-known policy;
- opponent 3: existing ai-b-expanded policy;
- police 72: existing police-b-pilot policy.
All 16 targets have previous isolated Windows higher-detail selection
evidence. Every other type/usage returns original. No player-a,
ai-a-pilot, unobserved traffic52/opponents13/31/37, or additional
police types until individual validation. Original eligibility class
and ranges, slot checks, fallbacks and wheel/force rules unchanged.
Legacy six traffic tire promotion remains a separate known-a flag;
extra traffic/AI/police tires remain original. Distance thresholds
and streaming budgets not intentionally changed. No CMake hooks
added. Current saved High Quality maps to prior traffic-a-all only.

Actual standalone routing test compiled/run Clang C++17 -Wall
-Wextra -Werror -O1 -g ASan/UBSan -fno-sanitize-recover=all:
10400 type/usage/mode combinations plus two sentinel cases,
exactly 16 eligible, all legacy modes identity. Tested blobs
pc_quality_route.h e88ebf84a669ecb095760ac6556d96bceabd89b6
test_pc_quality_route.cpp 978115bf04f04c8719b4bdf04a00e8630e2e393b.
Integration changes source-reviewed with unique replacement anchors;
full header regression, original generated shard compilation and
Windows build not run (container cannot resolve raw.githubusercontent.com
and does not have local full header checkout). Do not treat pure
routing test as complete integration proof.

Owner test: rebuild, export UC_PC_CAR_LOD=quality-combined,
UC_PC_CAR_TIRE_LOD=known-a, UC_PC_CAR_AI_TRACE=1,
UC_GX_DESYNC_TRACE=1, launch -LodResearch -GxProfile no-bulk.
Free roam, race and pursuit without hunting specific cars.
Check actual final body indices/coverage/fallback and no GX errors;
compare original mode at same resolution/route for performance.
Do not promote this mode into persistent High Quality before combined
loading, memory and rendering validation. Separate draw-distance
research should retain original LOD selection unless explicitly opted
in; avoid blindly extending global far clip or forcing high LOD.
