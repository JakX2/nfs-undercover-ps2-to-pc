#include "pc_profile_frontend.h"
#include <cassert>
#include <cstring>
int main() {
    assert(!std::strcmp(uc_pc_title_prompt("ps4",false),"Press the Cross Button to continue"));
    assert(!std::strcmp(uc_pc_title_prompt("keyboard",false),"Press Enter to Continue"));
    assert(!std::strcmp(uc_pc_title_prompt(nullptr,false),"Press Enter to Continue"));
    assert(!uc_pc_title_prompt(nullptr,true));
    for (const char* d : {"xbox","wii_classic","wii_remote","gamecube","","PS4","unknown"})
        assert(!uc_pc_title_prompt(d,false));
    assert(uc_pc_pad_frontend("xbox") && uc_pc_pad_frontend("ps4"));
    assert(!uc_pc_pad_frontend(nullptr) && !uc_pc_pad_frontend("keyboard") && !uc_pc_pad_frontend("wii_classic"));
}
