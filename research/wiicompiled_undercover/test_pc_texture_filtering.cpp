#include "pc_texture_filtering.h"
#include <cassert>
using namespace uc_tf;
int main() {
    assert(!parse("original") && parse("trilinear"));
    for(auto invalid:{"", "linear", "on", "Trilinear"}) {
        bool rejected=false;try {(void)parse(invalid);} catch(const std::runtime_error&) {rejected=true;}
        assert(rejected);
    }
    for(unsigned min=0;min<8;++min) for(unsigned mag=0;mag<2;++mag)
        for(unsigned levels=0;levels<4;++levels) for(unsigned projection=0;projection<2;++projection)
            for(unsigned indirect=0;indirect<8;++indirect) for(bool enabled:{false,true})
                assert(upgrade(enabled,levels,(min<<5)|(mag<<4),projection,indirect<<16)==
                    (enabled && levels>1 && min==5 && mag==1 && projection==0 && indirect==0));
}
