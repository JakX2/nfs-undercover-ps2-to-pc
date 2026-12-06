# Unified and custom soundtrack development

Status: planned, not implemented. On 2026-12-05 the owner requested
combining the previously planned unified district soundtrack and
custom music support into one development workstream. Preserve the
original soundtrack by default. Keep vehicle LOD and GX stability
research separate; do not change the public Alpha 0.1 baseline.

## Existing foundation

The current native port runs the original AEMS audio code via the
offline AOT bank adapter; see WIIKIT_AEMS_MAIN_MENU.md and
WIIKIT_AEMS_OFFLINE.md. This preserves original audio execution.
The original music-specific event/stream and mixer boundaries are
not yet identified. Do not suppress all AEMS banks or the complete
AX output to replace music: effects, engines, dialogue and pursuit
audio may share those paths.

## Shared soundtrack workstream

First identify the original EA Trax selection, district filters and
music transition lifecycle. Unified playback should make licensed
tracks available across all Tri-City districts, retaining the
player's enabled-song preferences. Avoid restarting a track solely
because of a district change when the original event lifecycle allows
it. Investigate GenNextMusicTrackID, MessageCarClassUpdate,
GetEATraxClassFilter, StartLicensedMusic, StartPursuitMusic and
MessageRoamStart as prior research leads; exact symbols, call paths
and effects require verification against the pinned owner executable.
Preserve pursuit, Speedbreaker, cutscene and scripted cues. Verify
whether ordinary race and menu music need independent policies.
Prefer modifying the original licensed-music selection path over
replacing the complete audio engine. Custom tracks should reuse the
verified music event, context, volume and transition integration.

## Proposed user experience

Optional Custom Music folder in the PC user-data directory (not in
original game assets). Potential soundtrack modes are Original, Unified, Custom and Mixed.
Mixed combines the unified licensed playlist with user tracks.
Final UI labels and context-specific controls remain design decisions. Initial implementation should target regular menu/free-roam/
race music after their original transitions are identified. Keep
scripted cutscene and adaptive pursuit music original initially.
Future playlist shuffle, next/previous, track metadata, independent
volume, and optional per-context folders. MP3, Ogg Vorbis, FLAC and
WAV are desired formats, subject to decoder/dependency evaluation.
No bundled user songs or copyrighted music assets.

## Implementation stages

1. Trace original music-only start, stop, track IDs, volume, pause,
   transition and context events without modifying playback.
2. Implement opt-in unified licensed-track selection, keeping track
   preferences and special music intact. Compare district transitions,
   ordinary races, and pursuit entry/exit against Original mode.
3. Establish a selective music suppression/replacement point and
   confirm that other audio is unaffected.
4. Build a host-side decoder/mixer with bounded buffering and
   nonblocking playback; evaluate dependencies and licensing.
   A separate audio callback must not perform filesystem I/O.
5. Add a private directory playlist and controls, originally off.
   Missing or corrupt files should be skipped; if no valid tracks
   remain, fall back to original music.
6. Verify menu, races, free roam, pursuit, pause, cutscenes, audio
   device changes, looping, transitions, volume and race completion.
   Use synthetic or freely licensed audio fixtures. Keep existing
   native audio timing and original mode as regression controls.

Do not claim music replacement is supported until the event/mix
boundaries and end-to-end playback are verified. No changes to
the runtime audio path are part of this proposal.

## Original data leads and bounded missing-string diagnostic (2026-12-05)

Inspected the owner-private RX9E69 DOL and extracted GLOBAL files
already available in the sandbox. Original DOL ASCII strings:
LicensedMusic at 805855D4, SFXObj_PFEATrax at 80586480,
EATraxInit at 8058656C, ForcePursuitMusic at 8059A214,
ForceLicensedMusic at 8059A228, MNotifyRoamStarted at 8059D590.
These are data addresses, NOT verified function entrypoints.
GLOBALMEMORYFILE.BIN (3012576 bytes) contains MUSIC_SONG_1
through MUSIC_SONG_30, eSongPlayability at file offset 0xD087,
MISSING STRING at 0x2A3FAE, Use All Trax at 0x2A4B39,
and the song/artist/CD formatting string at 0x2A4BD9.
These are localization/attribute leads; presence does not prove
a functioning original all-district mode or 30 playable tracks.
FRONTENDMEMORYFILE.BIN is only 16 bytes in this extraction.
Need original ELF symbols or verified DOL cross-references to
trace actual selection. No music logic changed.

Owner reported stray upper-right MISSING STRING during menu song
changes while legitimate song metadata renders at bottom.
Reused the verified RenderString/GetStringToRender hook in
pc_control_text.cmake, with diagnostic before existing rewrites.
UC_PC_MISSING_STRING_TRACE=1 opts in. Match exact terminated
UTF16 ASCII fallback, type-2 FEString, aligned RAM object/output.
Log GUID +12, object hash +16, language hash +100, and whether
existing bounded package-control helper finds FeMainMenu.fng.
The last flag describes current control, not object ownership.
Deduplicate by all four values; stop after 32 unique tuples.
No string suppression, guest writes, music or save changes.
Existing keyboard labels and other frontend hooks remain intact.
Synthetic test compiled and run Clang C++17 -Wall -Wextra -Werror
ASan/UBSan; exact text/negative cases, range checks, 100 repeats,
tuple distinction and saturation passed. CMake splice source-checked,
not a full Windows build. Owner test: rebuild existing integrated
target with UC_PC_CONTROL_TEXT=ON, export trace env in CLANG64,
launch normally, let two menu tracks change, paste only
UC_MISSING_STRING lines. Compare with screenshot timing. Use the
observed exact object identity before designing scoped suppression.
Custom music playback and unified selection remain unimplemented.

## Owner missing-string trace and targeted visual experiment (2026-12-05)

Owner Windows log from 9951e08, x3 internal resolution:
guid=00001BFC object=BA21E83F language=F1414FDE main_menu_control=0
guid=0010434F object=A6D27C83 language=DAEB4CDD main_menu_control=1
guid=000F635B object=545570C6 language=018D53CD main_menu_control=1

Read owner-private GLOBALB.BUN using the existing exploratory
JDLZ decoder (increased output bound to 10 MB for this audit).
FeChyron.fng at compressed offset 0x4C3DDC, decoded size 18192,
contains object A6D27C83 at decoded offset 0x44C0; serialized
default text "More Human Than Human". Same object hash in
INGAMEPAUSE.BUN at 0x15ED8 has serialized song/artist/album
format. Autosave_Overlay.fng at compressed offset 0x4BD98C,
decoded size 7052, contains 545570C6 at 0x1190 with SAVING...
default text. FEAnyMovie and FESubtitler contain BA21E83F
with default EVENT HANDLER and matching original GUID 1BFC.
The serialized FeChyron/Autosave GUIDs differ from the live
ones; hash association supports the song candidate but does
not prove exact runtime object ownership or screen position.

UC_PC_SONG_OVERLAY_FIX=1 opts into suppressing ONLY the observed
main-menu type-2 tuple 0010434F/A6D27C83/DAEB4CDD if its rendered
UTF16 text is exactly MISSING STRING and FeMainMenu has control.
The existing diagnostic runs first. New hook writes only the first
UTF16 terminator in the verified temporary render buffer, does not
mutate the language table, object, visibility, song or save state.
Other tuples (including autosave) and valid song text unchanged.
No default behavior change. Clang C++17 -Wall -Wextra -Werror
ASan/UBSan: 160 combinations + eight invalid range cases passed;
existing missing-string diagnostic test also passed. CMake splice
source-checked only. Owner Windows rebuild/test required: export
UC_PC_SONG_OVERLAY_FIX=1 with existing trace enabled, observe
two track changes, confirm upper-right text gone, bottom song
notification intact, and report UC_SONG_OVERLAY lines. If no
match or text persists, disable experiment and continue tracing.
Do not globally suppress missing strings or autosave indicators.

## First suppression rejected; second candidate experiment (2026-12-05)

Owner Windows test of af51d45 emitted
UC_SONG_OVERLAY suppressed fallback object=A6D27C83.
Nevertheless screenshot shows the upper-right MISSING STRING
still present; normal song metadata remains visible at bottom.
A loading overlay was also visible during that screenshot.
All three earlier missing-string tuples were observed again.
This rejects the first suppression as a sufficient visual fix;
it does not rule out additional rendering of the same object.

For the next controlled experiment, replace rather than broaden
the exact tuple in pc_song_overlay.h. Same explicit opt-in
UC_PC_SONG_OVERLAY_FIX=1 now selects 000F635B/545570C6/018D53CD,
the autosave-overlay-associated candidate. Main-menu control,
type 2, valid aligned RAM and exact terminated MISSING STRING
checks are unchanged. Legitimate saving/loading text remains
untouched; suppression of the first chyron tuple is removed.
If the missing fallback actually represents an important
save-status element, the visual probe is not a suitable final
fix; determine its original visibility/localization instead.
No state or global language edits, no default behavior change.

Actual local Clang C++17 -Wall -Wextra -Werror ASan/UBSan:
256 combinations + 8 invalid ranges and a separate event-handler
negative case passed. Existing diagnostic test rerun and passed.
CMake log change source-reviewed only. Windows integration and
screen result pending. Test same launch arguments, look for
UC_SONG_OVERLAY suppressed fallback object=545570C6, confirm
upper-right artifact and bottom track metadata, check save
notification remains usable. No soundtrack changes.

## Owner visual confirmation and launcher default (2026-12-05)

Owner confirmed "fixed" with a native Windows main-menu screenshot
showing Burning Fence song/artist/album at the bottom and no stray
upper-right missing-string text. Log from 0be425d contains all three
observed tuples and two successful suppression messages for 545570C6.
This validates the targeted visual correction in the tested context.
No suppression of A6D27C83 is required.

Enable the existing exact-match fix by default in the development
launcher. Explicit inherited UC_PC_SONG_OVERLAY_FIX=0 remains an
original-behavior comparison switch. Direct executable launches retain
the existing opt-in behavior. No C++ changes, no rebuild required for
owners already running 0be425d. Launcher edit source-checked; normal
launch without explicit opt-in still needs Windows smoke verification.
Actual save completion/indicator and other localization regressions
remain to be checked. Valid saving/loading text is not targeted and
save state is not modified. Unified/custom soundtrack still pending.

## Options menu recurrence (2026-12-05)

Owner screenshot shows upper-right MISSING STRING while Options
(EA Trax selection) is active and bottom song metadata is valid.
Main-menu correction was verified earlier, but only allows
FeMainMenu.fng control. This may be the same object in a different
context; a distinct object has not yet been demonstrated.
Original RX9E69 DOL contains FeMainMenu_Sub.fng and
FeOptionsScreen.fng strings (also FePauseOptionsMain.fng).
These are candidate names, not runtime package confirmation.

Extend diagnostic key from main-menu boolean to exact active package
name. Bounded control-list read: 128 nodes, 96-byte NUL-terminated
ASCII name (letters/digits/dot/underscore/hyphen); invalid pointer,
unterminated name, absent control or invalid character => unknown.
Trace still deduplicates and caps at 32 records. Current package
control does not establish object ownership. Existing exact tuple
000F635B/545570C6/018D53CD, UTF16 text and RAM/type guards unchanged.
Normal launcher retains previous fix. Separate opt-in
UC_PC_SONG_OVERLAY_OPTIONS=1 extends only the control whitelist to
FeMainMenu_Sub.fng and FeOptionsScreen.fng. Does not allow pause,
loading, gameplay or arbitrary packages. No change to save state,
song selection or valid saving text. Windows experiment pending.

Actual local Clang C++17 -Wall -Wextra -Werror ASan/UBSan:
updated missing-string test passed; existing 256 combinations + 8
range tests passed; new context tests passed (7 package names,
3 malformed names, invalid boundary, cyclic list, absent engine).
CMake splice source-checked, not integrated Windows-tested.
Rebuild and launch with trace and options experiment enabled; observe
song changes in main and Options menus. Paste UC_MISSING_STRING
and UC_SONG_OVERLAY lines. If another package or tuple is responsible,
do not broaden suppression without evidence. Overall frontend
artifact coverage remains incomplete.

## Exact EA Trax package confirmation (2026-12-05)

Owner Windows test of 39a8330 shows the upper-right fallback still
visible in Options, with intact bottom song notification. Trace:
UC_MISSING_STRING guid=000F635B object=545570C6 language=018D53CD package=FEJukebox.fng
Main-menu suppression still logged successfully twice. The exact
same tuple is observed under another active control package; this
is evidence of a shared fallback across contexts, not a second
distinct object. Previous guessed package names did not cover it.

Replace the two unverified experimental options names with exact
case-sensitive FEJukebox.fng. Still gated by
UC_PC_SONG_OVERLAY_OPTIONS=1; main-menu policy unchanged, other
packages and valid saving/loading messages excluded. No new asset,
launcher change or music logic change. Rebuilt and executed all
three existing local test programs with Clang C++17 -Wall -Wextra
-Werror ASan/UBSan: diagnostic test, 256 suppression combinations
plus 8 invalid ranges, and context test (9 names including case
mismatch, former candidates rejected, malformed pointers/names).
All passed. Windows test of new whitelist pending.

## Owner EA Trax visual confirmation (2026-12-05)

Owner reports "yup, fixed" after testing a196c39. This confirms
the EA Trax recurrence is resolved in the tested Windows build.
Combined with previous main-menu screenshot and trace evidence,
both affected contexts are now owner-validated.

Enable the existing FEJukebox.fng extension by default in the
development launcher; explicit UC_PC_SONG_OVERLAY_OPTIONS=0
retains main-menu-only behavior, and UC_PC_SONG_OVERLAY_FIX=0
disables suppression. Exact object, GUID, language, text and
package guards remain unchanged. No C++ changes or new assets.
Launcher edit source-checked, not independently Windows-tested.
Other frontend packages, languages and save-indicator regression
coverage remain outstanding. Unified/custom soundtrack still pending.

## EA Trax VPAK record audit and Carbon class hypothesis (2026-12-05)

Read owner-private ATTRIBUTES.BIN, SHA256
ab6f05ea142785862eb8b33fa6961ec9df7e9484c69b630a70709394ed04b070.
VPAK string-relative base 0x80, PtrN relocation entries at
0xe6c98..0x10b500, 12-byte big-endian triples. Join all 90
MUSIC_SONG/ARTIST/CD numbered references by relocation destination,
case-insensitively. Exactly 30 contiguous 36-byte records at
0x8de84..0x8e2bc (exclusive). Three serialized zero pointer
fields at +4/+12/+20; song 30 reverses song/CD label positions,
so do not hardcode label order. Unique event candidates at +0x18,
all high byte 1; +0x1c equals 3 for all; +0x20 values 1,2,3
occur exactly ten times each. These are candidate field semantics,
not verified runtime enum names. Embedded ATTRIBUTES at +0x3a0
in GLOBALMEMORYFILE.BIN is byte-identical to standalone file.

Owner suggests inherited Carbon car-class soundtrack logic.
Consistent with three groups and existing Use All Trax localization.
Carbon's class-based soundtrack is documented:
https://www.gamespot.com/articles/three-lane-track-revved-for-nfs-carbon/1100-6157931/
Community reference reports a Play All Trax option:
https://vgost.fandom.com/wiki/Need_for_Speed%3A_Carbon
Undercover PS2 district grouping independently described:
https://racingsoundtracks.com/game/need-for-speed-undercover
These are leads only, not verified equivalence of enum values or
selector code. Undercover may reuse class filtering with district
context. Do not write group=0 or group=3 across every record.

New audit_eatrax.py validates original input SHA and relocation
bounds and emits private metadata, optionally checks embedded copy.
Symbol mode selects relevant named WiiKit generated units from
owner-local symbols.tsv, checks original DOL SHA and text extents,
and outputs names, addresses, sizes and function digests only.
Actual original record audit and embedded byte comparison passed.
Three unittest methods passed (valid fixture, four malformed
record variants and bad hash, synthetic symbol selection).
Actual generated symbol report unavailable here; Drive search
for NfsMWRelease returned no results. Need owner-local filtered
report to verify GetEATraxClassFilter, MessageCarClassUpdate,
GenNextMusicTrackID and related function paths. No runtime edits,
original assets committed or rebuild required.

## Named function verification and original-path trace (2026-12-05)

Owner supplied filtered generated symbols.tsv report. All 176
reported sized function SHA256 digests matched private pinned DOL.
Verified original instructions (not just symbol-name inference):
- DALOptions::Get/SetEATraxClassFilter 800CAF14/800CBA18 read/write
  profile object +0x2AA98 (addis +3, displacement -0x5568).
  At 800CD388 the original toggle converts zero to one and nonzero
  to zero. This confirms a binary setting, not which value is all.
- InitializeEATrax 8014BB24 builds two enabled masks at 8062AA78
  and +0x18 from JukeboxEntry 12-byte records, byte +8 values
  1/2/3 select first/second/both; zero selects neither.
  Stores filter argument at +0x14 and +0x2C. Working masks
  copied from originals into +4/+0x1C. Counts at +8/+0x20.
- GenNextMusicTrackID 8014D670 uses selected bank from this+0x2D4,
  counts working mask bits, picks a bit, removes it and resolves
  selected index via JukeboxEntry key. No direct group comparison
  observed in this function. Empty working mask reloads original
  and returns zero; don't replace it with an unconditional shuffle.
- StartLicensedMusic 8014B444 distinguishes explicit nonzero event
  request and automatic call to selector at 8014B6E8; actual event
  stored to this+0x294 at 8014B79C. Keep special state checks.
- MessageCarClassUpdate 8014DE4C reads message+0x1C into r5,
  passes literal string at 80586684 ("carclass"), active project
  handle and value to original 804A9D08. Confirms inherited
  Pathfinder class parameter, not current class-to-district mapping.
- NotifyChyron 8014D848 resolves current song index/key and sends
  current-song DAL update at 8014D930. Distinct from actual event
  selection; capture both to correlate what user hears/sees.

New optional UC_PC_EATRAX_TRACE=1 inserts four read-only probes
at verified translated function anchors, without changing guest
registers, original control flow, masks, preference, audio or saves.
Log initial filter argument and two masks; original class update
value/parameter/handle; licensed explicit request/selected event,
project slot and selector bank; chyron record key/index/bank/event.
Cap 128 records per kind, default off. No proprietary generated
code committed. The four function fingerprints were independently
reconstructed with WiiKit's pinned emitter using verified original
DOL bytes, no-comments form. Compiled actual transformed private
function fixture under CMake/Clang17, including same-source-owner
composition; modified class read offset rejected at configuration.
Standalone C++17 -Wall -Wextra -Werror ASan/UBSan test with eight
threads and 8000 counter attempts passed. Three process runs
(absent, 0, 1) produced 0/0/512 log lines respectively; 128 each
of four types with enabled trace. Full integrated Windows build
not run. Need owner Windows trace during main-menu track changes,
free roam and district transitions, ideally same car across districts.
Compare requested/selected events against private 30-record group
inventory. If class updates absent or masks already complete,
investigate original Pathfinder projects rather than force profile
filter or edit group fields. No unified soundtrack implemented.

## Owner runtime trace and playlist identity audit (2026-12-05)

Owner log of 1c79ba1: 10 initializations, eight licensed starts
(all requested=0, project_slot=0; banks 0 and 1), no class update
logs, 128 chyron records (127 repetitions of one tuple).
Both masks equal at every init; first three 3FFFFFFF (30 bits),
remaining seven 12628AA0 (10 bits). Both filter arguments 0 and 1
appear with each mask, so neither directly explains this difference.
Join eight selected events to original attribute data: groups
1/2/3 are all represented (five/ two/one starts respectively);
district identity is not logged. Event 01E1B72B does not match
the enabled mask when naively using MUSIC_SONG suffix minus one.
Do not assume label suffix equals JukeboxEntry ID.

Rechecked original Jukebox::Default (800B00FC) builds entries
with ID from attribute-array index and playability byte from
record +0x1C. DALOptions::IncEATraxSongPlayability at 800CD308
toggles individual bytes between zero and three.
InitializeEATrax builds masks from these preferences, unless
DAL key 0x13C1 returns nonzero (then effective state zero).
The owner proposes the same songs in each region; preferred
policy is a common eligible playlist respecting per-song choices.
Do not force all bits on or rewrite region data prematurely:
equal masks already observed and no district-specific selector
has been demonstrated. Need verify original track ID ordering
and any change to saved Jukebox state.

Extend trace with bounded read-only 30-entry snapshots, indexed
by verified unique ID rather than list order, state and event,
caller return address and raw DAL result. At most 16 changed
snapshots; invalid bounds, unexpected count, duplicate IDs or
unexpected state/event shape skip report. Add original selector
epilogue trace (8014D670 verified digest) of bank, selected ID,
remaining mask and return event, including zero result. Dedup
consecutive identical chyron tuples per thread. Original playback,
saved prefs, class messages and pursuit behavior unchanged.

Actual local checks: new playlist fixture compiled and passed
Clang C++17 -Wall -Wextra -Werror ASan/UBSan with reversed ID
order, bad count/address/ID/event/state, duplicate ID and report
cap. Existing eight-thread trace test rerun absent/0/1:
0/0/385 lines (one chyron, 128 each other existing kind).
Reconfigured and compiled private original-function fixture
with fifth hook and same-source-owner composition. No full
Windows build, actual playlist snapshot or unified behavior
validated yet. Next compare all-enabled EA Trax and chosen
preferences, same car across districts without reloading save
if possible. Only independent diagnostics committed.

## All-enabled owner trace and Jukebox key correction (2026-12-05)

Owner log of 6c37d4b after requested all-enabled EA Trax test:
eight initializations, six mask pairs 3FFFFFFF and two 12628AA0.
After last full-mask initialization, bank 1 selects ID 1,
remaining 3FFFFFFD, record key EA98206A, licensed event 016F6D00
(song 2, original group 2); then ID 27, remaining 37FFFFFD,
key C521B2C9, licensed event 015EA255 (song 28, original group 1).
No mask reinitialization between these two selections. Bank 0
earlier selected ID 4, key F3E25827, event 01A7B7E7 (song 5,
group 2), remaining 3FFFFFEF. All three are automatic requests,
project slot 0. No class update messages; three distinct
chyron lines only. All three ID/suffix relationships agree
with suffix minus one, but do not assume all 30 without audit.

Original automatic selector already draws from a full 30-bit
working pool in the observed gameplay sequence, removing selected
bits and retaining unselected bits; this contradicts an unconditional
10-song restriction in the tested context. No geographic/district
marker in trace, so cannot prove all districts or boundary continuity.
No need to force all songs on, patch group values or change saved
class setting based on current evidence. Owner can use all-enabled
EA Trax for the observed common playlist; verify in other districts
before calling unified soundtrack complete. Original gameplay
music and preference behavior unchanged.

No playlist snapshot emitted: previous diagnostic incorrectly
required JukeboxEntry +4 to have event high byte 1. Rechecked
private original 8014D670 and 8014B444: former returns attribute
record key (not event); latter resolves key via attribute lookup
and reads actual event at record +0x18. Jukebox::Default also
stores key at entry +4. Correct snapshot field to nonzero key
and rename selector output record_key, snapshot mode to dal_result.
Keep count/ID/state/bounds/report limits. No change to original
guest code or hook sites. Actual local Clang C++17 -Wall -Wextra
-Werror ASan/UBSan playlist fixture with non-event key high byte
passed; eight-thread trace test off/on produced 0/385 lines;
private reconstructed original function CMake fixture rebuilt
successfully. Full Windows snapshot validation pending.
No proprietary input or generated code committed.

## 2026-12-06: original-state correction and guarded shared-playlist pilot

Reopened the owner-private RX9E69 ELF and matching DOL. SHA256 respectively fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0 and 16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4. Rechecked actual instructions: the InitializeEATrax switch at 8014BBC0/8014BBDC uses state 1 for the first bank, 2 for the second, and 4 (not 3) for both. Zero and 3 fall through without adding a track. The original DAL song toggle at 800CD314 writes 3 when enabling a disabled track. The original initialization gate forces effective state zero when the value returned through DAL 0x13C1 is zero, not nonzero as an earlier note incorrectly suggested. This corrects the earlier disassembly description. Actual runtime enum/state values must still be sampled; the earlier full-mask observations are real and should not be discarded. The bounded snapshot reader now accepts states 0 through 4 instead of rejecting state 4. No inference that bank IDs equal geographic districts.

SetupEATrax (801D63F4) compares the original music attribute +0x20 group with the FEJukeboxScreen filter at +0xDC to determine which entries appear in the options list. This establishes a frontend group filter, not a geographical playback filter. The automatic licensed selector does not read that group directly. Music_RequestTransition (80291A10) also contains original event-specific pursuit/tutorial/race transitions; no edits to these paths.

Opt-in UC_PC_EATRAX_UNIFIED=1 pilot at the existing fingerprint-checked initializer splice, immediately before 8014BCA4 copies the original masks to the working pools. Read the validated 30-entry snapshot by unique ID. Preserve the DAL zero gate and disabled state 0. For the experiment, treat states 1, 2, 3 and 4 as eligible in a common pool, consistent with the UI's state-3 enable write and original recognized states; 1/2 may represent context-specific eligibility, so sharing both banks is an intentional experimental policy, not a verified district-only filter. Require original masks and counts to match the verified state mapping exactly and the table pointer to equal 8062AA78. If any guard fails, do not modify anything. If both original masks already equal the common pool, do nothing. Otherwise write only original masks and their counts and update the two registers that the unchanged original instructions use to populate the working masks. Leave the shuffle cursor/reset logic, track-key/event mapping, saved preferences, volume, audio transport, scripted cues and pursuit code untouched. This does not guarantee no audible side effects or uninterrupted district transitions until tested. No forced all-ones mask, no edits to game assets, no default behavior change. If a ten-track mask reflects twenty genuinely disabled records, the experiment intentionally leaves it alone rather than undoing the user's preferences.

UC_EATRAX_UNIFIED reports applied/unchanged/gated/invalid/mismatch and before/common masks, bounded to 32 records. Existing trace reports original masks and raw playlist state before modification. Use UC_PC_EATRAX_TRACE=1 for diagnosis, separately from the pilot. The launcher inherits these variables; no permanent setting until gameplay validation.

Actual local validation: Clang C++17 -Wall -Wextra -Werror ASan/UBSan nonrecovering. Exact committed helper/test blobs baf42313fd13bcabaad5a54434690022c8ff0708 / 11f28e4da8ccc770cee0ab66db528ffd8ecc530f passed 3125 five-entry combinations, full 30-entry and disabled cases, zero gate, mask/count mismatch and guarded writes. Exact updated trace/playlist fixture blobs c2f440eea1c26eaf5f6ecc052913fd661d04d315 / e8e55c2b15373792cbfbf68fe51675398b91d955 passed reversed IDs, state 4, invalid state 5, pointer/count/key bounds, dedup and report cap. Synthetic C++ fixture copying the exact new initializer injection and original working-mask store interfaces compiled and passed absent/enabled environment modes, valid mixed states, zero gate, invalid count and mismatch. This is not a full CMake translation or Windows game build; existing function fingerprint and anchor unchanged. Owner test: rebuild, launch with both variables, check original and common mask/status, then drive across districts with all desired tracks enabled. Test a disabled track, menu, ordinary race and pursuit. If status=unchanged with ten bits and the snapshot has twenty zero states, investigate the source of those preferences before changing logic further. If status=mismatch or invalid, use the captured state/mask to revise the hypothesis. If all masks already contain 30 bits but audible playback remains restricted, investigate Pathfinder events and district transitions. Unified district behavior and custom music are not yet verified. Public pre-alpha unchanged.

## 2026-12-06: owner trace, Career submenu fallback and corrected state mapping

Owner trace shows exact fallback tuple 000F635B/545570C6/018D53CD under FeMainMenu_Sub.fng, matching the reported Career screenshot. Add only this exact case-sensitive package to the existing UC_PC_SONG_OVERLAY_OPTIONS extension; retain main-menu and FEJukebox behavior, exact tuple, temporary UTF16 text match and RAM/type guards. Other observed tuples, including unknown gameplay packages, are not targeted. The legitimate track metadata and actual save state are untouched. Updated context test and header blobs ee0158618cd0d03ab24a989ad5aea36f7392ee23 / aa64ec0caaa12defa4589a631c9c5b6357a6d017 passed local Clang C++17 -Wall -Wextra -Werror ASan/UBSan, including the three recognized packages, negative names, malformed pointers and cyclic list. Windows visual verification pending.

The first owner playlist snapshot (caller 800AFEB4, DAL result 1) has all 30 entries at state 3, with masks 3FFFFFFF/3FFFFFFF. The next changed snapshot (caller 800B0F64, DAL result 1) contains nine entries at state 3 and 21 at zero; both masks equal 12628A80. Original ELF disassembly identifies 800B0F64 as the return site after Jukebox::LoadData (800B0EB4) calls InitializeEATrax at 800B0F60. LoadData reads each entry ID, record key and state from SpeedScript; the state byte store is at 800B0F44. Thus the observed reduction follows saved-data loading, not a demonstrated district filter. Do not overwrite disabled songs or modify save data. Ask owner to enable desired songs after loading career and then repeat district test. No UC_EATRAX_UNIFIED lines were present, so the pilot was not verified active; could be older build or missing environment variable.

Correction to the immediately preceding section: the original comparison at 8014BBDC is cmpwi 0,4 followed by bf 0 (bge), which rejects 4 and higher; state 3 reaches the both-bank code at 8014BC40. Runtime snapshots confirm the correct mapping is 0 neither, 1 first, 2 second, 3 both. The earlier reading of state 4 was wrong. The unified helper now accepts only 0..3, rejects other values without writes, and retains exact original-mask/count checks. Updated helper and fixture blobs 71b69251c8337267ef2ae1423b94f5fb6f6332b9 / 66d5d5db29066d0d2aaa3f0717f84747153e51ee passed local Clang C++17 -Wall -Wextra -Werror ASan/UBSan, 1024 combinations plus invalid state, original-mask mismatch, zero gate and guarded write tests. The original snapshot reader can still report state 4 for diagnosis; the helper will refuse it. A common pool of nine enabled songs will be left unchanged by design. Unified district behavior remains unverified. No game asset, profile, public build or original audio transport changes.
