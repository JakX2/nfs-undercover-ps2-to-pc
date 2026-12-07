#include "gx_write_watch_shadow.h"
#include <cassert>
#include <cstdio>
#include <random>
int main() {
    UcWatchShadow s;
    std::mt19937 rng(721);
    uint64_t eligible=0,candidates=0,mismatch=0,dirty=0,failed=0,stable=0,stable_mismatch=0,bytes=0,stable_bytes=0;
    for(unsigned i=0;i<200000;++i) {
        auto pre=static_cast<UcWatchProbe>(rng()%3),post=static_cast<UcWatchProbe>(rng()%3);
        bool same=(rng()%2)!=0;
        size_t size=65536+rng()%1048576;
        unsigned probes=0,compares=0;
        auto probe=[&]{++probes;return probes==1?pre:post;};
        auto exact=[&]{++compares;return same;};
        assert(s.compare(size,probe,exact)==same && compares==1);
        assert(probes==(pre==UcWatchProbe::clean?2u:1u));
        if(pre!=UcWatchProbe::unavailable) ++eligible;
        if(pre!=UcWatchProbe::clean) continue;
        ++candidates;bytes+=size;if(!same) ++mismatch;
        if(post==UcWatchProbe::dirty) ++dirty;
        else if(post==UcWatchProbe::unavailable) ++failed;
        else if(!same) ++stable_mismatch;
        else {++stable;stable_bytes+=size;}
    }
    assert(s.attempted==200000 && s.eligible==eligible && s.candidates==candidates && s.candidate_bytes==bytes);
    assert(s.mismatch==mismatch && s.post_dirty==dirty && s.post_failed==failed && s.stable==stable && s.stable_mismatch==stable_mismatch && s.stable_bytes==stable_bytes);
    assert(s.candidates==s.post_dirty+s.post_failed+s.stable+s.stable_mismatch);
    std::puts("UC_WRITE_WATCH_SHADOW_TEST cases=200000 passed=1");
}
