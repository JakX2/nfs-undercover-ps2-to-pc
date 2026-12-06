#include "pc_settings.h"
#include <cassert>
#include <sstream>
int main(){
    auto read=[](const std::string& text){std::istringstream input(text);return uc_read_settings(input);};
    auto defaults=read("");assert(defaults.brightness==100&&!defaults.fxaa&&!defaults.smaa&&!defaults.racing_pad);
    for(int level=70;level<=150;++level){
        for(const auto* mode:{"off","fxaa","smaa"}){
            auto c=read("brightness="+std::to_string(level)+"\nantialiasing="+mode+"\nkeyboard_preset=custom\ngamepad=pc\n");
            assert(c.brightness==level&&c.fxaa==(std::string_view(mode)=="fxaa")&&c.smaa==(std::string_view(mode)=="smaa")&&!c.keyboard_wasd&&c.racing_pad);
        }
    }
    assert(read("keyboard_preset=wasd\n").keyboard_wasd);
    for(auto invalid:{"brightness=69","brightness=151","brightness=100.0","brightness=nan","brightness=100\nbrightness=120","keyboard_preset=bad"}){
        bool rejected=false;try{(void)read(invalid);}catch(const std::runtime_error&){rejected=true;}assert(rejected);
    }
}
