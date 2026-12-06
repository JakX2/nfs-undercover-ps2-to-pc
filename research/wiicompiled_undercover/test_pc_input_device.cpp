#include "pc_settings.h"
#include <cassert>
#include <sstream>
int main() {
    auto read=[](const char* text){std::istringstream in(text);return uc_read_settings(in);};
    const auto legacy=read("input=auto\ngamepad=pc\n");
    assert(legacy.control_device==UcControlDevice::legacy && legacy.input==0 && legacy.racing_pad);
    for(auto text:{"control_device=keyboard\ninput=pad\ngamepad=pc\n","gamepad=pc\ninput=pad\ncontrol_device=keyboard\n"}) {
        auto c=read(text);assert(c.control_device==UcControlDevice::keyboard && c.input==2 && !c.racing_pad);
    }
    for(auto text:{"control_device=wii_classic\ninput=keyboard\ngamepad=pc\n","gamepad=pc\ninput=keyboard\ncontrol_device=wii_classic\n"}) {
        auto c=read(text);assert(c.control_device==UcControlDevice::wii_classic && c.input==1 && !c.racing_pad);
    }
    for(auto text:{"control_device=wii_remote","control_device=gamecube","control_device=xbox","control_device=playstation","control_device=custom","control_device=keyboard\ncontrol_device=wii_classic"}) {
        bool rejected=false;try{(void)read(text);}catch(const std::runtime_error&){rejected=true;}assert(rejected);
    }
    assert(uc_keyboard_title(nullptr,false));assert(!uc_keyboard_title(nullptr,true));
    assert(uc_keyboard_title("keyboard",false));assert(!uc_keyboard_title("wii_classic",false));
    assert(!uc_keyboard_title("invalid",false));
    assert(read("keyboard_preset=wasd\ncontrol_device=keyboard").keyboard_wasd);
    assert(!read("keyboard_preset=custom\ncontrol_device=keyboard").keyboard_wasd);
}
