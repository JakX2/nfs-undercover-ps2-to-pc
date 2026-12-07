#include "pc_visibility_trace.h"
#include <cassert>
struct PPCContext { uint32_t r[32]{}; uint32_t lr=0; };
int main() {
    PPCContext c{}; c.r[3]=0x1234;c.lr=0x803c2000;
    {
        uc_visibility::Scope<PPCContext> outer(c,"CullView");
        assert(uc_visibility::parent==(uc_visibility::enabled()?1u:0u));
        {
            uc_visibility::Scope<PPCContext> inner(c,"WhatSectionsShouldWeDraw");
            c.r[3]=42;
        }
        assert(uc_visibility::parent==(uc_visibility::enabled()?1u:0u));
        assert(c.r[3]==42 && c.lr==0x803c2000);
    }
    assert(uc_visibility::parent==0);
    uc_visibility::next.store(uc_visibility::limit);
    { uc_visibility::Scope<PPCContext> capped(c,"capped"); }
    assert(uc_visibility::parent==0 && c.r[3]==42);
}
