#pragma once
#include <stdexcept>
#include <string_view>

enum class UcControlDevice { legacy, keyboard, wii_classic };
inline UcControlDevice uc_parse_control_device(std::string_view s) {
    if(s=="keyboard") return UcControlDevice::keyboard;
    if(s=="wii_classic") return UcControlDevice::wii_classic;
    throw std::runtime_error("expected keyboard or wii_classic");
}
inline const char* uc_control_device_name(UcControlDevice d) {
    switch(d) {
        case UcControlDevice::keyboard:return "keyboard";
        case UcControlDevice::wii_classic:return "wii_classic";
        default:return "legacy";
    }
}
// The launcher sets this environment value for translated frontend helpers.
// Unknown explicit values fail closed to the original console prompt.
inline bool uc_keyboard_title(const char* device,bool legacy_custom) {
    return device ? std::string_view(device)=="keyboard" : !legacy_custom;
}
