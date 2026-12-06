#include "pc_fxaa.h"
#include <cassert>
int main() {
    assert(!uc_fxaa::parse("off"));
    assert(uc_fxaa::parse("fxaa"));
    for(auto invalid:{"", "on", "FXAA", "msaa", "0", " fxaa"}) {
        bool rejected=false;
        try { (void)uc_fxaa::parse(invalid); } catch(const std::runtime_error&) { rejected=true; }
        assert(rejected);
    }
}
