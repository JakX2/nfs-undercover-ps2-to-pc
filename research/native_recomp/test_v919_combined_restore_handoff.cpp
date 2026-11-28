// Original-free synthetic call/return corridor. Both public witnesses run in
// the same CPU state; no original game instructions or translated code.
#include "wii_gpr_restore_v736.h"
#include "wii_si_handler_return_v725.h"
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>

using namespace undercover::wii;
namespace {
constexpr uint32_t H=0x80004000u,L=0x80006000u,R=0x80007000u;
constexpr uint32_t Frame=0x80010000u,Stack=0x80020000u;
constexpr uint32_t Nop=0x60000000u,Blr=0x4e800020u,Bctrl=0x4e800421u;
constexpr uint32_t RestoreSite=H+36u;
constexpr uint32_t restore_call=0x48000001u|((L-RestoreSite)&0x03fffffcu);
constexpr uint32_t helper_target=H+0xc0u;
constexpr uint32_t bl(uint32_t from,uint32_t to){return 0x48000001u|((to-from)&0x03fffffcu);}
struct Cr {bool lt=false,gt=false,eq=false,so=false;};
struct Mmu {
    std::map<uint32_t,uint32_t> words;
    uint8_t byte=0;
    uint8_t* get_ptr(uint32_t a){return words.count(a&~3u)?&byte:nullptr;}
    uint32_t read32(uint32_t a)const{return words.at(a);}
};
struct Cpu {
    Mmu mmu;
    std::array<uint32_t,32> gpr{};
    std::array<Cr,8> cr{};
    uint32_t pc=H,lr=R,msr=0x32u,srr0=0x80008000u,srr1=0x8032u;
    uint32_t ctr=5u,xer=0u,dispatch_saved_ctx=0u;
    uint64_t inst_count=100u;
    bool is_running=true,in_callback=false;
};
void need(bool x){if(!x)throw std::runtime_error("combined restore witness did not preserve its synthetic contract");}
unsigned check(unsigned fault){
    Cpu c;
    for(unsigned i=0;i<32u;++i)c.gpr[i]=0x12340000u+13u*i;
    c.gpr[1]=Stack;c.gpr[11]=Frame;
    auto captured=c.gpr;
    for(unsigned i=17u;i<32u;++i){
        c.mmu.words[Frame-60u+4u*(i-17u)]=captured[i];
        c.mmu.words[L+4u*(i-17u)]=(32u<<26)|(i<<21)|(11u<<16)|
            (uint32_t(int32_t(-60)+4*int32_t(i-17u))&0xffffu);
    }
    c.mmu.words[L+60u]=Blr;
    c.mmu.words[H]=Nop;c.mmu.words[H+4u]=Nop;
    for(unsigned i=0;i<5u;++i)c.mmu.words[H+8u+4u*i]=bl(H+8u+4u*i,helper_target);
    c.mmu.words[H+28u]=Bctrl;
    c.mmu.words[H+32u]=Nop;
    c.mmu.words[RestoreSite]=restore_call;
    c.mmu.words[H+40u]=Nop;c.mmu.words[H+44u]=Blr;
    c.mmu.words[R]=Nop;c.mmu.words[helper_target]=Blr;
    SiHandlerReturnWitness handler({H,H+0x100u,H+4u,R,Nop});
    need(handler.capture(c));
    c.inst_count+=50u;c.pc=c.lr=H+4u;
    need(handler.start(c,H+4u,true));
    need(handler.before(c,H+4u,Nop,true));
    ++c.inst_count;
    for(unsigned slot=1u;slot<=5u;++slot){
        const uint32_t pc=H+4u*(slot+1u);
        c.pc=pc;c.lr=pc;
        need(handler.before_authenticated(c,pc,c.mmu.read32(pc),true,slot));
        if(fault==1u&&slot==2u){
            c.inst_count+=2u;c.pc=c.lr=pc+4u;
            need(!handler.helper_returned(c,pc+4u,2u,true,slot)&&handler.failure()==8u);
            return fault;
        }
        // Two original callee instructions and the following caller label.
        c.inst_count+=3u;c.pc=c.lr=pc+4u;
        need(handler.helper_returned(c,pc+4u,2u,true,slot));
    }
    const uint32_t callback_pc=H+28u;
    need(c.pc==callback_pc);
    need(handler.before_authenticated_indirect(c,callback_pc,Bctrl,true,6u));
    const uint64_t call_tick=c.inst_count;
    if(fault==2u){
        c.inst_count+=13u;c.pc=c.lr=callback_pc+4u;
        need(!handler.callback_returned(c,callback_pc+4u,call_tick,true,true,6u)&&
             handler.failure()==8u);
        return fault;
    }
    c.inst_count+=15u;c.pc=c.lr=callback_pc+4u;
    need(handler.callback_returned(c,callback_pc+4u,call_tick,true,true,6u));
    need(handler.before(c,H+32u,Nop,true));
    ++c.inst_count;c.pc=RestoreSite;c.lr=RestoreSite;
    if(fault==3u){
        c.mmu.words[RestoreSite]=Nop;
        need(!handler.before_authenticated(c,RestoreSite,Nop,true,12u)&&handler.failure()==8u);
        return fault;
    }
    need(handler.before_authenticated(c,RestoreSite,restore_call,true,12u));
    for(unsigned i=17u;i<32u;++i)c.gpr[i]^=0x55aa55aau;
    if(fault==4u)c.mmu.words[Frame-60u]^=1u;
    GprRestoreWitness restore({RestoreSite,L,restore_call,17u,11u,-60});
    bool started=restore.start(c,RestoreSite,restore_call,handler.entry_gprs());
    if(fault==4u){need(!started&&restore.failure()==2u);return fault;}
    need(started&&restore.stage()==1u);
    c.pc=L;c.lr=RestoreSite+4u;
    need(restore.entry(c,L)&&restore.stage()==2u);
    for(unsigned i=0u;i<=15u;++i){
        ++c.inst_count;
        uint32_t pc=L+4u*i;
        uint32_t word=c.mmu.read32(pc);
        if(fault==5u&&i==1u){
            ++c.inst_count;
            need(!restore.before(c,pc,word)&&restore.failure()==4u);
            return fault;
        }
        need(restore.before(c,pc,word));
        if(i<15u)c.gpr[17u+i]=captured[17u+i];
    }
    ++c.inst_count;c.pc=c.lr=RestoreSite+4u;
    if(fault==6u){
        c.gpr[31u]^=1u;
        need(!restore.returned(c,c.pc)&&restore.failure()==6u);
        return fault;
    }
    need(restore.returned(c,c.pc)&&restore.stage()==4u&&restore.visits()==16u);
    need(handler.restore_returned(c,c.pc,restore.visits(),true,12u));
    need(handler.before(c,H+40u,Nop,true));
    ++c.inst_count;c.pc=H+44u;c.lr=R;
    if(fault==7u){
        c.gpr[14u]^=1u;
        need(!handler.before(c,H+44u,Blr,true)&&handler.failure()==5u);
        return fault;
    }
    need(handler.before(c,H+44u,Blr,true));
    c.pc=c.lr=R;
    need(handler.poll(c,true)&&handler.stage()==4u);
    c.inst_count+=2u-UNDERCOVER_WII_GUEST_ONLY_DISPATCH;
    if(fault==8u){
        ++c.inst_count;
        need(!handler.resumed(c,R,Nop,true)&&handler.failure()==7u);
        return fault;
    }
    need(handler.resumed(c,R,Nop,true)&&handler.stage()==5u);
    return 0u;
}
}
int main(){
    unsigned valid=0u,refused=0u;
    for(unsigned fault=0u;fault<=8u;++fault){
        const auto result=check(fault);
        need(result==fault);
        if(fault)++refused;else ++valid;
    }
    need(valid==1u&&refused==8u);
    std::cout<<"V919_COMBINED_RESTORE synthetic=1 valid=1 refused=8 original_execution=0\n";
}
