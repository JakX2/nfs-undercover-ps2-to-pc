// Link with the single owner-private, patched f_803505D0 function extracted
// from uc_pc_startup.cpp (not the whole shard) and pinned runtime/mem.cpp.
#include "ppc.h"
#include "mem.h"
#include "pc_settings.h"
#include <cassert>
#include <cstdio>
#include <cstdlib>
uint8_t* g_mem;
constexpr uint32_t sda=0x8070e8e0, obj=0x81001000;
constexpr uint32_t state=0x8070c38c, black=0x8070c394;
constexpr uint32_t abort_flag=0x8070c364, error=0x8070bdcc;
constexpr uint32_t obj_ptr=0x8070c35c, chain_ptr=0x8070c360;
unsigned chain, render, copies, flips;
uint32_t ticks;
void f_803505D0(PPCContext&);
void ppc_call_indirect(PPCContext&,uint32_t a) { assert(a==0x80004000u); ++chain; }
uint32_t ppc_io_read(uint32_t,int) { std::abort(); }
void ppc_io_write(uint32_t,uint32_t,int) { std::abort(); }
void f_8052A824(PPCContext& c) { c.r[3]=0; c.r[4]=ticks+=1012500; }
void f_80350DA8(PPCContext& c) { assert(c.r[3]==obj); assert(c.r[5]==0); ++render; }
void f_8034F334(PPCContext&) { std::abort(); }
void f_8034F3EC(PPCContext&) { std::abort(); }
void f_8016FB88(PPCContext& c) { assert(c.r[3]==1); ++copies; }
void f_8016FA84(PPCContext&) { ++flips; }
void reset(bool skip) {
    std::memset(g_mem+0x8070bd00,0,0x1000);
    std::memset(g_mem+obj,0,24);
    st32(0x800000f8,243000000);
    st32(obj_ptr,obj); st32(chain_ptr,0x80004000); st8(obj+17,1);
    chain=render=copies=flips=ticks=0;
    uc_pc_settings.skip_wii_warnings=skip;
}
void retrace(unsigned n) {
    PPCContext c{}; c.r[1]=0x81700000; c.r[13]=sda; c.r[3]=n;
    c.r[29]=0x1234; c.r[30]=0x5678; c.r[31]=0x9abc; c.lr=0x80012340;
    f_803505D0(c);
    assert(c.r[1]==0x81700000 && c.lr==0x80012340 && c.r[29]==0x1234 && c.r[30]==0x5678 && c.r[31]==0x9abc);
}
int main() {
    assert(mem_init());
    reset(true);
    for(unsigned i=1;i<=6;++i) {
        retrace(i);
        assert(ld32(state)==5 && ld32(black)==i);
        assert(ld8(obj+18)==(i==6));
        assert(chain==i && render==i && copies==i && flips==i);
    }
    reset(false);
    for(unsigned i=1;i<=10;++i) retrace(i);
    assert(ld32(state)==0 && !ld8(obj+18) && chain==10 && !render && !copies && !flips);
    for(int guard=0;guard<4;++guard) {
        reset(true);
        if(guard==0) st8(abort_flag,1);
        if(guard==1) st32(obj_ptr,0);
        if(guard==2) st8(obj+17,0);
        if(guard==3) st32(error,1);
        retrace(1); retrace(2);
        assert(ld32(state)==0 && !ld8(obj+18) && chain==2 && !render && !copies && !flips);
    }
    reset(true); st32(error,1); retrace(1); st32(error,0);
    for(unsigned i=2;i<=7;++i) retrace(i);
    assert(ld8(obj+18)==1 && chain==7 && render==6 && copies==6 && flips==6);
    std::puts("UC_BOOT_RETRACE_TEST original wait, 6-frame completion, four guards, disc-error recovery passed");
}
