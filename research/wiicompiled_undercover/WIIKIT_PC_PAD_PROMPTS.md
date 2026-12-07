# Experimental PC gamepad prompt art

Owner confirmed PSA bypass and PS4 controller smoke test. Original
controls screen still displays the Classic illustration and labels.

Two owner-local prompt packs were generated from the new original
controller icon sheets, not captured game textures. Each has nine
32x32 RGBA8 full mip chains in existing selector order, 49140 bytes.
PS4 SHA256 7b48d45cfce2ceaeb0e6b23b4b5746f7c76f0d279db80f386c6124ab8ad2e1d3
Xbox SHA256 75e7008e304d02ed399935a8bb9d2851ed4dcbf7fa40e33ff9cee8cd3350526e

Names: undercover_pc_prompts_ps4.rgba and undercover_pc_prompts_xbox.rgba.
Place both in C:\UC-private. Existing keyboard packs are untouched.
Build with UC_PC_CONTROL_OVERRIDE=ON (existing renderer pipeline).
Launch with UC_PC_PAD_ART=1 and an Xbox or PS4 preset. Launcher
requires an exact 49140-byte pack and forwards its path. Unset the
flag and restart to restore original Classic glyphs.

Slots A/B map to A/B or Cross/Circle for menu usage; both Plus variants
map to Menu/OPT, R/L to RT/LT or R2/L2, Minus to View/SHR. X/Y are
intentionally excluded at selection time, despite placeholders in
the file, because their meanings differ between menu and driving.
The remaining replacements still operate on shared textures, not
action identifiers: A/B may be misleading in driving/tutorial
contexts and Plus/Minus can serve additional menu actions. Keep the
pilot opt-in until actual screens are checked. No new bindings, no
global replacement of unrecognized textures. Wii Classic and keyboard
selection retain previous behavior. Original diagram and callouts
are unchanged; a separate scoped FNG layout pass is required.

Validation: both mip chain sizes, alpha range, preview and ZIP CRC
integrity checked locally. Standalone selector test actually passed
Clang C++17 -Wall -Wextra -Werror ASan/UBSan, including all nine slots,
three accepted lengths, exclusion mask, zero mask, invalid lengths,
unknown hash, null data and dimensions. Local header SHA256
19f49e46201642bcdf719aa3527bae4c6b8370e0038e09aab2f8ebf5ab0e8bd4;
test SHA256 46683b4713a207514d6ab0a9f9886814d7da6c3b6a4594e70732074787202e23.
Launcher/renderer edits source-reviewed only, Windows compilation and
in-game artwork still pending. No proprietary assets committed.
