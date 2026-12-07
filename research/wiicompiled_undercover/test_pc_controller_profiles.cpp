#include "pc_input_device.h"
#include <cassert>
#include <cstdio>
int main() {
    for (auto name : {"keyboard", "wii_classic", "xbox", "ps4"}) {
        auto device = uc_parse_control_device(name);
        assert(std::string_view(uc_control_device_name(device)) == name);
        assert(uc_pc_racing_device(device) == (std::string_view(name)=="xbox" || std::string_view(name)=="ps4"));
        assert(uc_keyboard_title(name, false) == (std::string_view(name)=="keyboard"));
    }
    for (auto name : {"", "gamecube", "wii_remote", "XBOX", "playstation", "legacy"}) {
        bool rejected=false;
        try { (void)uc_parse_control_device(name); } catch(const std::runtime_error&) { rejected=true; }
        assert(rejected);
    }
    assert(!uc_pc_racing_device(UcControlDevice::legacy));
    assert(uc_keyboard_title(nullptr,false));
    assert(!uc_keyboard_title(nullptr,true));
    std::puts("UC_PC_CONTROLLER_PROFILES_TEST passed");
}
