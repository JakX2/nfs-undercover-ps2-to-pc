# Future custom soundtrack support

Status: proposed, not implemented. Requested by project owner on
2026-12-05 as a later PC-port feature. Keep independent of vehicle
LOD experiments and preserve the original soundtrack by default.

## Existing foundation

The current native port runs the original AEMS audio code via the
offline AOT bank adapter; see WIIKIT_AEMS_MAIN_MENU.md and
WIIKIT_AEMS_OFFLINE.md. This preserves original audio execution.
The original music-specific event/stream and mixer boundaries are
not yet identified. Do not suppress all AEMS banks or the complete
AX output to replace music: effects, engines, dialogue and pursuit
audio may share those paths.

## Proposed user experience

Optional Custom Music folder in the PC user-data directory (not in
original game assets). Select Original, Custom, or Mixed playlist
mode. Initial implementation should target regular menu/free-roam/
race music after their original transitions are identified. Keep
scripted cutscene and adaptive pursuit music original initially.
Future playlist shuffle, next/previous, track metadata, independent
volume, and optional per-context folders. MP3, Ogg Vorbis, FLAC and
WAV are desired formats, subject to decoder/dependency evaluation.
No bundled user songs or copyrighted music assets.

## Implementation stages

1. Trace original music-only start, stop, track IDs, volume, pause,
   transition and context events without modifying playback.
2. Establish a selective music suppression/replacement point and
   confirm that other audio is unaffected.
3. Build a host-side decoder/mixer with bounded buffering and
   nonblocking playback; evaluate dependencies and licensing.
   A separate audio callback must not perform filesystem I/O.
4. Add a private directory playlist and controls, originally off.
   Missing or corrupt files should be skipped; if no valid tracks
   remain, fall back to original music.
5. Verify menu, races, free roam, pursuit, pause, cutscenes, audio
   device changes, looping, transitions, volume and race completion.
   Use synthetic or freely licensed audio fixtures. Keep existing
   native audio timing and original mode as regression controls.

Do not claim music replacement is supported until the event/mix
boundaries and end-to-end playback are verified. No changes to
the runtime audio path are part of this proposal.
