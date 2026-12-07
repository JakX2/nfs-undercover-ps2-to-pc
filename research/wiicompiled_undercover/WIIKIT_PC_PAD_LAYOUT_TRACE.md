# PC pad prompt coverage and layout inventory

Owner screenshots at 67655d8 confirm Cross, Circle, L2, R2 and SHR
rendered on Windows. The map shows original Classic X/Y and the controls
screen retains the original diagram. X/Y were excluded deliberately.

New optional UC_PC_PAD_ART_FULL=1 enables all nine slots for a menu
visual test, in addition to the existing UC_PC_PAD_ART=1 launcher flag.
The existing 49140-byte packs already contain X=Y/Triangle and Y=X/Square
for the respective Xbox/PS4 menu mappings. No replacement pack needed.
Without the full flag the prior seven-slot behavior is unchanged.
This is STILL global shared-texture substitution, not action-aware:
driving/tutorial prompts may be inaccurate. Do not enable by default
for release. Keyboard and Classic launcher paths unchanged.

UC_PC_PAD_LAYOUT_TRACE=1 for explicit Xbox/PS4 profiles adds a bounded,
read-only inventory at the existing RenderObject hook (requires
UC_PC_CONTROL_TEXT=ON build). Scope is active FeControllerConfig_Rev.fng,
types 1, 2, 5, distinct GUID/hash/type/language tuples, max 512 per native
thread. Package ownership is a screen scope, not proof every observed
object belongs to that package. Correlate with original FNG before
hiding objects. No original data or translated sources committed.
No suppression or geometry changes yet.

Local Clang C++17 ASan/UBSan smoke test of the trace header with mocked
existing package and memory helpers passed deduplication, scope,
invalid pointer and capacity checks. Committed integrated fixture uses
the real existing helpers and remains unrun here. Renderer and CMake
changes source-reviewed only; Windows build and full glyph coverage
pending. Existing pack base levels visually inspected from ZIP, all
nine slots present. Disabling UC_PC_PAD_ART_FULL restores prior behavior;
disabling UC_PC_PAD_LAYOUT_TRACE removes diagnostic output on restart.
