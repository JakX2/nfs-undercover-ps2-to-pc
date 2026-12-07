#include "gx_exact_equal.h"
#include <cassert>
#include <cstdio>
#include <chrono>
#include <random>
#include <vector>
using namespace uc_exact;
int main() {
    const auto fast=choose(true);
    assert(choose(false)==baseline);
    assert(fast(nullptr,nullptr,0));
    std::mt19937 rng(842);
    for(size_t n=1;n<=512;++n) {
        for(size_t off=0;off<32;++off) {
            std::vector<uint8_t> a(n+off),b(n+31-off);
            auto* p=a.data()+off;auto* q=b.data()+31-off;
            for(size_t i=0;i<n;++i) p[i]=q[i]=uint8_t(rng());
            assert(fast(p,q,n));
            const size_t k=rng()%n;q[k]^=0x80;
            assert(!fast(p,q,n));
        }
    }
    for(unsigned i=0;i<2000;++i) {
        size_t n=1+rng()%262144,off=rng()%64;
        std::vector<uint8_t> a(n+off,0x55),b(n+63-off,0x55);
        auto* p=a.data()+off;auto* q=b.data()+63-off;
        assert(fast(p,q,n));
        q[(i%3==0)?0:(i%3==1?n-1:rng()%n)]^=1;
        assert(!fast(p,q,n));
    }
    std::printf("UC_GX_EXACT_TEST cases=18384 equal_and_mismatch=1 avx2=%d\n",int(supported()));
    if(!supported()) return 0;
    using Clock=std::chrono::steady_clock;
    constexpr size_t n=128*1024,regions=128,loops=20000;
    std::vector<uint8_t> a(n*regions,0x55),b=a;
    // Indirect call through volatile pointer avoids loop-invariant hoisting.
    auto bench=[&](Equal fn){ Equal volatile call=fn;size_t hits=0;auto t=Clock::now();
        for(size_t i=0;i<loops;++i){const auto k=(i*17)%regions*n;hits+=call(a.data()+k,b.data()+k,n);}
        assert(hits==loops);return std::chrono::duration<double,std::milli>(Clock::now()-t).count();};
    for(int i=0;i<3;++i) {
        double x=bench(baseline),y=bench(fast);
        std::printf("UC_GX_EXACT_BENCH baseline_ms=%.3f avx2_ms=%.3f\n",x,y);
    }
}
