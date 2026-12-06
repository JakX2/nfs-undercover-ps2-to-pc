#include "gx_write_watch_epochs.h"
#include <cassert>
#include <cstdio>
#include <random>
#include <array>
int main() {
    UcWriteWatchEpochs e(32);
    auto old = e.now();
    assert(e.clean(2, 4, old));
    assert(e.mark(4));
    assert(!e.clean(2, 4, old));
    assert(!e.clean(4, 4, old));
    assert(e.clean(5, 3, old));
    assert(e.clean(2, 4, e.now()));
    assert(!e.clean(31, 2, old));
    assert(!e.clean(0, 0, old));
    assert(!e.clean(0, 1, e.now()+1));
    assert(!e.mark(32));
    UcWriteWatchEpochs random(128);
    std::array<uint64_t,128> ref{};
    std::mt19937 rng(31);
    for (unsigned i=0;i<200000;++i) {
        if (rng()%2) { auto p=rng()%128; assert(random.mark(p)); ref[p]=random.now(); }
        auto first=rng()%128, n=1+rng()%(128-first);
        uint64_t since=rng()%(random.now()+1);
        bool expected=true;
        for (auto j=first;j<first+n;++j) expected &= ref[j]<=since;
        assert(random.clean(first,n,since)==expected);
    }
    std::puts("UC_WRITE_WATCH_EPOCH_TEST cases=200000 passed=1");
}
