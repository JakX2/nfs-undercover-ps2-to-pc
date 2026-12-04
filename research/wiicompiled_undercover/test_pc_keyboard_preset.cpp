#include "pc_settings.h"
#include <cassert>
#include <sstream>
#include <cstdio>
int main() {
    for (auto input : {"", "keyboard_preset=arrows\n"}) {
        std::istringstream s(input);
        assert(!uc_read_settings(s).keyboard_wasd);
    }
    std::istringstream selected("keyboard_preset=wasd\nhud_position=edge\nscale=3\n");
    const auto c=uc_read_settings(selected);
    assert(c.keyboard_wasd && c.hud_margin==64 && c.scale==3);
    for (auto input : {"keyboard_preset=unknown\n", "keyboard_preset=\n", "keyboard_preset=arrows\nkeyboard_preset=wasd\n"}) {
        std::istringstream s(input);
        bool rejected=false;
        try { (void)uc_read_settings(s); } catch (const std::runtime_error&) { rejected=true; }
        assert(rejected);
    }
    std::puts("UC_PC_KEYBOARD_PRESET_TEST passed");
}
