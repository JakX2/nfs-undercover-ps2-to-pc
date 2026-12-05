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
