#pragma once
#include <stdexcept>
#include <string_view>

enum class UcControlDevice { legacy, keyboard, wii_classic, xbox, ps4 };
inline UcControlDevice uc_parse_control_device(std::string_view s) {
    if(s=="keyboard") return UcControlDevice::keyboard;
    if(s=="wii_classic") return UcControlDevice::wii_classic;
    if(s=="xbox") return UcControlDevice::xbox;
    if(s=="ps4") return UcControlDevice::ps4;
    throw std::runtime_error("expected keyboard, wii_classic, xbox or ps4");
}
inline const char* uc_control_device_name(UcControlDevice d) {
    switch(d) {
        case UcControlDevice::keyboard:return "keyboard";
        case UcControlDevice::wii_classic:return "wii_classic";
        case UcControlDevice::xbox:return "xbox";
        case UcControlDevice::ps4:return "ps4";
        default:return "legacy";
    }
}
inline bool uc_pc_racing_device(UcControlDevice d) {
    return d==UcControlDevice::xbox || d==UcControlDevice::ps4;
}
// The launcher sets this environment value for translated frontend helpers.
// Unknown explicit values fail closed to the original console prompt.
inline bool uc_keyboard_title(const char* device,bool legacy_custom) {
    return device ? std::string_view(device)=="keyboard" : !legacy_custom;
}
