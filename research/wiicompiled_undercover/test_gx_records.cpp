#include "gx_records.h"
#include <cassert>
#include <cstdio>
#include <random>
#include <vector>

int main() {
    UcGxRecordState cache;
    std::mt19937 rng(12345);
    std::array<uint32_t,256> guest{}, renderer{};
    std::array<uint32_t,0x1058> xguest{}, xrender{};
    uint32_t mask=0xffffff;
    unsigned skipped_bp=0,skipped_xf=0;
    for (unsigned i=0;i<200000;++i) {
        uint32_t r=rng()%256;
        if (r==0xfe) { mask=rng()&0xffffff; continue; }
        uint32_t v=(rng()%2)?guest[r]:(rng()&0xffffff);
        guest[r]=(guest[r]&~mask)|(v&mask); mask=0xffffff;
        bool need=cache.bp_needed(r,guest[r]);
        if (need) renderer[r]=guest[r]; else ++skipped_bp;
        assert(renderer==guest);
        // Every command outside the allowlist is emitted even when repeated.
        for (auto cmd:{0x45u,0x47u,0x48u,0x52u,0x63u,0x64u,0x65u,0x66u,0xe0u,0xe7u,0xfeu}) {
            assert(cache.bp_needed(cmd,0)); assert(cache.bp_needed(cmd,0));
        }
        uint32_t a=rng()%xguest.size(),n=std::min<uint32_t>(1+rng()%16,xguest.size()-a);
        if (rng()%2) for(uint32_t j=0;j<n;++j) xguest[a+j]=rng();
        if(cache.xf_needed(a,n,xguest.data()+a)) std::memcpy(xrender.data()+a,xguest.data()+a,n*4);
        else ++skipped_xf;
        assert(xrender==xguest);
    }
    assert(skipped_bp && skipped_xf);
    // Test the exact pointer transition against the original byte loop.
    constexpr uint32_t mask29=0x1fffffffu, wrap=0x20000000u;
    std::array<uint8_t,32> data{}, reference{}, actual{};
    unsigned eligible=0;
    for (unsigned i=0;i<1000000;++i) {
        uint32_t at=(rng()%2?0x10000000u:0u)+(rng()%0xc0000u)*32;
        uint32_t ptr=at|(rng()%2?wrap:0), base=at- (at>=64?64:0);
        uint32_t end=0;
        switch(rng()%5) {case 0:end=at+32;break;case 1:end=at+64;break;case 2:end=at;break;case 3:end=at+16;break;}
        int n=(rng()%8)?32:16;
        if (!uc_fifo_contiguous(ptr,end,n)) continue;
        ++eligible;
        uint32_t ref=ptr;
        for(int j=0;j<n;++j) {
            uint32_t a=ref&mask29;
            assert(a==at+uint32_t(j));
            reference[j]=data[j]=uint8_t(rng());
            ++a;
            if(end&&a==(end&mask29)) ref=(base&mask29)|wrap;
            else ref=(ref&wrap)|a;
        }
        std::memcpy(actual.data(),data.data(),32);
        assert(actual==reference && uc_fifo_advance(ptr,base,end)==ref);
    }
    assert(!uc_fifo_contiguous(0x17fffffu,0,32));
    assert(!uc_fifo_contiguous(0x1800000u,0,32));
    assert(!uc_fifo_contiguous(0x14000000u,0,32));
    assert(!uc_fifo_contiguous(0x10000000u,0x10000010u,32));
    assert(uc_fifo_contiguous(0x17fffe0u,0,32));
    assert(uc_fifo_contiguous(0x13ffffe0u,0,32));
    std::printf("UC_GX_RECORD_TEST iterations=200000 bp_skips=%u xf_skips=%u fifo_cases=1000000 eligible=%u passed=1\n",skipped_bp,skipped_xf,eligible);
}
