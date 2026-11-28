// Original-free dual-policy native IRQ leaf completion and dispatch clock test.
// The return edge is a host transition under V438, not another PPC instruction.
#include "wii_irq_leaf_finish_v927.h"
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
using namespace undercover::wii;

namespace {
constexpr uint32_t Resume=0x80004010u,Rfi=0x80005000u,Caller=0x80006000u;
constexpr uint32_t Other=0x100u,Mask=8u,Extract=0x54638ffeu,Blr=0x4e800020u;
constexpr uint32_t RfiWord=0x4c000064u,Nop=0x60000000u;
struct Cr{bool lt=false,gt=false,eq=false,so=false;};
struct Mmu {
    std::map<uint32_t,uint32_t> words;
    uint8_t placeholder=0;
    uint8_t* get_ptr(uint32_t a) {
        return words.count(a&~3u)?&placeholder:nullptr;
    }
    uint32_t read32(uint32_t a)const{return words.at(a);}
};
struct Cpu {
    std::array<uint32_t,32> gpr{};
    std::array<uint32_t,8> gqr{};
    std::array<Cr,8> cr{};
    Mmu mmu;
    uint32_t pc=Resume,msr=0x8032u,srr0=0u,srr1=0u;
    uint32_t lr=Caller,ctr=17u,xer=0x80000000u;
    uint64_t inst_count=100u;
    bool is_running=true,in_callback=false,dispatch_saved_ctx=false;
};
void need(bool valid){if(!valid)throw std::runtime_error("V927 guest dispatch test failure");}
struct Fixture {
    Cpu c;
    ExternalReturnWitness restored;
    IrqLeafFinishWitness finish{{Resume,Extract,Caller,Nop}};
    explicit Fixture(bool prior_ee) {
        c.mmu.words={{Resume,Extract},{Resume+4u,Blr},{Rfi,RfiWord},{Caller,Nop}};
        for(unsigned i=0;i<32;++i)c.gpr[i]=0x10000000u+i*17u;
        c.gpr[3]=0x12340000u|(prior_ee?0x8000u:0u);
        need(restored.capture(c,Other|Mask,Mask));
        c.pc=Rfi;c.msr=0x32u;c.srr0=Resume;c.srr1=0x8032u;c.inst_count=300u;
        need(restored.before_rfi(c,Rfi,RfiWord,Other,Mask));
        c.pc=Resume;c.msr=0x8032u;
        need(restored.poll(c,Other,Mask)&&restored.poll(c,Other,Mask));
        c.inst_count+=2u-UNDERCOVER_WII_GUEST_ONLY_DISPATCH;
        need(restored.resume(c,Resume,Extract,Other,Mask));
        need(finish.start(c,restored,prior_ee,Resume,Extract,true));
        // Emulate only the effect of this synthetic rlwinm fixture.
        c.gpr[3]=unsigned(prior_ee);
        ++c.inst_count;c.pc=Resume+4u;
        need(finish.before_blr(c,Resume+4u,Blr,true));
        c.pc=Caller;
        need(finish.poll(c,true)&&finish.stage()==3u);
    }
};
}
int main(){
    constexpr uint64_t host_ticks=1u-UNDERCOVER_WII_GUEST_ONLY_DISPATCH;
    unsigned valid=0,refused=0;
    for(bool prior_ee:{false,true}){
        Fixture good(prior_ee);
        good.c.inst_count+=host_ticks;
        need(good.finish.dispatch(good.c,Caller,true));
        ++good.c.inst_count;
        need(good.finish.returned(good.c,Caller,Nop,true)&&good.finish.stage()==5u);
        ++valid;
        Fixture bad_dispatch(prior_ee);
        bad_dispatch.c.inst_count+=1u-host_ticks;
        need(!bad_dispatch.finish.dispatch(bad_dispatch.c,Caller,true)&&
             bad_dispatch.finish.failure()==4u);
        ++refused;
        Fixture bad_caller(prior_ee);
        bad_caller.c.inst_count+=host_ticks;
        need(bad_caller.finish.dispatch(bad_caller.c,Caller,true));
        need(!bad_caller.finish.returned(bad_caller.c,Caller,Nop,true)&&
             bad_caller.finish.failure()==5u);
        ++refused;
    }
    need(valid==2u&&refused==4u);
    std::cout<<"V927_LEAF_DISPATCH synthetic=1 valid=2 refused=4 original_execution=0\n";
}
