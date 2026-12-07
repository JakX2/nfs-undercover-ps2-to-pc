#pragma once
#include <string_view>

// Explicit startup profiles only; legacy and console layouts retain their UI.
inline bool uc_pc_pad_frontend(const char* device) {
    return device && (std::string_view(device)=="xbox" || std::string_view(device)=="ps4");
}
inline const char* uc_pc_title_prompt(const char* device, bool legacy_custom) {
    if (!device) return legacy_custom ? nullptr : "Press Enter to Continue";
    const std::string_view d(device);
    if (d=="keyboard") return "Press Enter to Continue";
    if (d=="ps4") return "Press the Cross Button to continue";
    // Xbox already uses the original A label. Do not rewrite it.
    return nullptr;
}
