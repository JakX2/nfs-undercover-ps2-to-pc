# RX9E69 input descriptor investigation

Owner-local translated function inspection identifies a 16-byte input
descriptor table at 8056DED0 in GameDevice::FetchWiiValues (802CD790).
The loop terminates when the third word is zero; the output scalar array
advances four bytes per entry. Word 0 selects a device (zero is wildcard
in the preceding filter), word 1 selects conversion kind, word 2 is an
unresolved identifier/sentinel and word 3 selects the physical control.
Kind 2 uses a button mask, reading KPAD +60 for device 2 or the base hold
field otherwise. Kind 1 for device 2 has two known analog selectors:
100001 reads +7C (left trigger), 100000 reads +80 (right trigger).
Kind 0 dispatches through the 54-entry table at 8059F24C. These are
physical-input descriptors, not proven gameplay-action assignments.

Sim::Exists checks the simulation pointer in the SDA; Sim::GetState
returns zero for absent simulation or the object's +28 field.
GameFlowManager::IsPaused compares that result to 4. The condition in
FetchWiiValues also depends on a device flag at +BB6, state 3, an SDA
word at r13-2420 hex, and another helper. Its observed purpose is an
early scalar-clear path, not a verified menu/driving selector. Do not
use it alone to activate MW bindings.

FindButtonTextureHashForAction and FindButtonNameHashForFEString resolve
seven category strings beginning at 8058F0B0 spaced 16 bytes apart,
using dispatch tables at 8058F120 and 8058F13C. The category strings
and raw descriptor contents still require the owner's original DOL.
Action-level mapping and texture asset IDs remain unresolved.

New standalone pc_input_table.py extracts this bounded inventory from
an owner-local DOL, without changing guest code, memory or data. It
rejects malformed/unmapped sections, mismatched conversion jump targets,
and missing descriptor terminator. It is revision-specific research,
not full DOL authentication. A nonzero identifier is tentatively
checked for a printable string, not assumed to be a pointer. Category
strings are reported in physical order, not switch enum order.

Run: python pc_input_table.py /path/to/owner/main.dol
Keep the resulting report private. No game-derived source or table dump
is included in this commit. No rebuild or live controller change.

Local validation: four synthetic unittest cases passed (extraction,
bad jump table, bounds, missing sentinel). Actual owner DOL parsing and
action identification remain unverified. Next use descriptor IDs and
the action-consumer tables to establish the Xbox/DS4 mappings, then
connect matching prompt art. Fixed presets only; no custom binding
editor in initial release.
