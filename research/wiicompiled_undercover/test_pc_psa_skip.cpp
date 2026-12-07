#include "pc_psa_skip.h"
#include <cassert>
int main() {
    for (const char* d:{"keyboard","xbox","ps4"}) {
        assert(uc_psa_profile(d,nullptr));assert(uc_psa_profile(d,"1"));
        assert(!uc_psa_profile(d,"0"));assert(!uc_psa_profile(d,"garbage"));
    }
    for (const char* d:{"wii_classic","wii_remote","gamecube","legacy","","PS4"})
        assert(!uc_psa_profile(d,"1"));
    assert(!uc_psa_profile(nullptr,"1"));
    UcPsaOnce once;
    for (uint32_t s=0;s<32;++s) if(s!=15) assert(!once.take(true,s,true));
    assert(!once.take(false,15,true));assert(!once.take(true,15,false));
    assert(once.take(true,15,true));assert(!once.take(true,15,true));
}
