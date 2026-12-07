#include "gx_vertex_simd.h"
#include <cassert>
#include <cstdio>
#include <chrono>
#include <random>
#include <vector>
static float scalar(const uint8_t* q,unsigned fmt,float sc) {
    unsigned u=fmt<2?q[0]:(unsigned(q[0])<<8)|q[1];
    int v=static_cast<int>(u);
    if(fmt==1 && u>=128) v-=256;
    if(fmt==3 && u>=32768) v-=65536;
    return v*sc;
}
static void ref(const uint8_t* q,unsigned fmt,unsigned n,float sc,float* out) {
    for(unsigned i=0;i<n;++i) out[i]=scalar(q+i*(fmt<2?1:2),fmt,sc);
}
int main() {
    if(!uc_vertex::available()) { std::puts("UC_VERTEX_SIMD_TEST unsupported=1");return 0; }
    std::mt19937 rng(541);
    unsigned cases=0;
    for(unsigned fmt=0;fmt<4;++fmt) for(unsigned n=2;n<=3;++n) {
        const unsigned sz=n*(fmt<2?1:2);
        for(unsigned i=0;i<25000;++i) {
            unsigned off=i%16;
            std::vector<uint8_t> bytes(off+sz);
            auto* p=bytes.data()+off;
            for(unsigned k=0;k<sz;++k) p[k]=uint8_t(rng());
            float sc=1.0f/float(uint32_t(1)<<(i%32));
            float a[4]={0,0,0,123},b[4]={0,0,0,123};
            ref(p,fmt,n,sc,a);
            assert(uc_vertex::decode(p,fmt,n,sc,b));
            assert(!std::memcmp(a,b,sizeof a));++cases;
        }
    }
    float out[4]={1,2,3,4};
    assert(!uc_vertex::decode(nullptr,4,3,1,out));
    assert(!uc_vertex::decode(nullptr,0,1,1,out));
    assert(!uc_vertex::decode(nullptr,0,4,1,out));
    assert(out[0]==1 && out[3]==4);
    std::printf("UC_VERTEX_SIMD_TEST cases=%u passed=1\n",cases);
    using Clock=std::chrono::steady_clock;
    constexpr size_t count=1<<18;
    std::vector<uint8_t> src(count*6);
    for(auto& b:src) b=uint8_t(rng());
    std::vector<float> a(count*3),b(count*3);
    using Fn=void(*)(const uint8_t*,unsigned,unsigned,float,float*);
    Fn volatile scalar_call=ref;
    using Simd=bool(*)(const uint8_t*,unsigned,unsigned,float,float*);
    Simd volatile simd_call=uc_vertex::decode;
    for(int trial=0;trial<3;++trial) {
        auto t=Clock::now();
        for(size_t i=0;i<count;++i) scalar_call(src.data()+i*6,3,3,1.0f/16384,a.data()+i*3);
        auto m=Clock::now();
        for(size_t i=0;i<count;++i) assert(simd_call(src.data()+i*6,3,3,1.0f/16384,b.data()+i*3));
        auto e=Clock::now();
        assert(!std::memcmp(a.data(),b.data(),a.size()*sizeof(float)));
        std::printf("UC_VERTEX_SIMD_BENCH scalar_ms=%.3f simd_ms=%.3f\n",std::chrono::duration<double,std::milli>(m-t).count(),std::chrono::duration<double,std::milli>(e-m).count());
    }
}
