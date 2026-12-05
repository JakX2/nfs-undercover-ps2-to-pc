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
