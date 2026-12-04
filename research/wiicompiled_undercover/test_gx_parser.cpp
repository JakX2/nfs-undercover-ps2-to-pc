// Build with -DUC_GX_GENERATED='"/path/to/uc_gx_fastpath.cpp"'
// and -ffunction-sections -fdata-sections -Wl,--gc-sections on Linux.
// Directly exercise the generated translation unit, not a copied model.
#include UC_GX_GENERATED
#include <cassert>
#include <random>
#include <array>

static bool same(const VtxFmt& a,const VtxFmt& b) {
    return a.lo==b.lo && a.hi==b.hi && a.pos_fmt==b.pos_fmt && a.nrm_fmt==b.nrm_fmt &&
        a.pos_n==b.pos_n && a.nbt==b.nbt && a.nidx3==b.nidx3 && a.pos_sc==b.pos_sc && a.nrm_sc==b.nrm_sc &&
        !std::memcmp(a.col_fmt,b.col_fmt,sizeof a.col_fmt) && !std::memcmp(a.tc_fmt,b.tc_fmt,sizeof a.tc_fmt) &&
        !std::memcmp(a.tc_n,b.tc_n,sizeof a.tc_n) && !std::memcmp(a.tc_sc,b.tc_sc,sizeof a.tc_sc) &&
        !std::memcmp(a.mtx_default,b.mtx_default,sizeof a.mtx_default);
}
int main() {
    assert(uc_parser_on && uc_parser_profile);
    std::mt19937 rng(12345);
    for (unsigned i=0;i<100000;++i) {
        unsigned v=rng()%8;
        const unsigned regs[]={0x30,0x40,0x50,0x60,0x70+v,0x80+v,0x90+v,0xa0+v,0xb0+v};
        cp[regs[rng()%9]]=rng();
        for (unsigned k=0;k<8;++k) {
            int stride=-1;
            auto got=uc_vertex_format(k,stride);
            auto want=vtx_fmt(k);
            assert(same(got,want) && stride==vertex_size(want));
            got=uc_vertex_format(k,stride);
            assert(same(got,want) && stride==vertex_size(want));
        }
        size_t n=rng()%257, off=rng()%8;
        std::vector<uint8_t> bytes(n+off);
        size_t z=n ? rng()%(n+1) : 0;
        if(z<n) bytes[off+z]=uint8_t(1+rng()%255);
        for(size_t j=z+1;j<n;++j) bytes[off+j]=rng();
        // data()+0 is sufficient even for an empty vector; no loads at n=0.
        const uint8_t* p=bytes.empty()?nullptr:bytes.data()+off;
        assert(uc_zero_prefix(p,n)==z);
    }
    assert(uc_parser_stats.format_hits+uc_parser_stats.format_misses==1600000);
    assert(uc_parser_stats.format_hits && uc_parser_stats.format_misses);
    std::printf("UC_GX_PARSER_TEST format_checks=1600000 hits=%llu misses=%llu zero_prefix_cases=100000 passed=1\n",
        (unsigned long long)uc_parser_stats.format_hits.load(),(unsigned long long)uc_parser_stats.format_misses.load());
}
