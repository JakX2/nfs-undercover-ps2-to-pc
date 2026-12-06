#pragma once
#include <stdexcept>
#include <string_view>

enum class UcControlDevice { legacy, keyboard, xbox, playstation, wii_classic };
inline UcControlDevice uc_parse_control_device(std::string_view s) {
    if(s=="keyboard") return UcControlDevice::keyboard;
    if(s=="xbox") return UcControlDevice::xbox;
    if(s=="playstation") return UcControlDevice::playstation;
    if(s=="wii_classic") return UcControlDevice::wii_classic;
    throw std::runtime_error("expected keyboard, xbox, playstation or wii_classic");
}
inline bool uc_pc_pad_style(UcControlDevice d) {
    return d==UcControlDevice::xbox || d==UcControlDevice::playstation;
}
inline const char* uc_control_device_name(UcControlDevice d) {
    switch(d) {
        case UcControlDevice::keyboard:return "keyboard";
        case UcControlDevice::xbox:return "xbox";
        case UcControlDevice::playstation:return "playstation";
        case UcControlDevice::wii_classic:return "wii_classic";
        default:return "legacy";
    }
}
inline const char* uc_title_prompt(UcControlDevice d,bool legacy_custom=false) {
    if(d==UcControlDevice::keyboard || (d==UcControlDevice::legacy&&!legacy_custom)) return "Press Enter to Continue";
    if(d==UcControlDevice::playstation) return "Press Cross to Continue";
    if(d==UcControlDevice::xbox) return "Press A to Continue";
    return nullptr; // original Wii/legacy-custom text
}
