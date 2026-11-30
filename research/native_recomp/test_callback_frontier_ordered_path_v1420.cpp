// Original-free executable: two valid same-length PPC paths, distinct order.
// Every instruction, edge and location is synthetic and independently written.
#include "wii_callback_frontier_v829.h"
#include "wii_frontier_ordered_path_v1420.h"
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
using namespace undercover::wii;

constexpr std::uint32_t Root=0x80006000u;
constexpr std::uint32_t Setter=0x80008000u, Getter=0x80009000u;
constexpr std::uint32_t Stack=0x80020000u;
constexpr std::uint32_t Nop=0x60000000u, Store=0x90810008u;
constexpr std::uint32_t BeqSkip3=0x4182000cu, BSkip3=0x4800000cu;
constexpr std::uint32_t bl(std::uint32_t from,std::uint32_t target) {
    return 0x48000001u|((target-from)&0x03fffffcu);
}
constexpr auto labels=[] {
    std::array<CallbackFrontierWord,27> rows{};
    for (unsigned i=0;i<rows.size();++i)
        rows[i]={Root+4u*i,Nop};
    rows[2].word=Store;
    rows[5].word=Store;
    rows[14].word=Store;
    rows[8].word=BeqSkip3; // beq label 11, otherwise label 9
    rows[10].word=BSkip3;  // b label 13
    rows[24].word=bl(Root+4u*24u,Setter);
    rows[26].word=bl(Root+4u*26u,Getter);
    return rows;
}();
constexpr CallbackFrontierExpectation expected={
    Root,Root+4u*27u,Root,labels,
    {{{Root+4u*24u,Setter,3u},{Root+4u*26u,Getter,5u}}}
};

struct Cr {bool lt=false,gt=false,eq=false,so=false;};
struct Mmu {
    std::map<std::uint32_t,std::uint8_t> bytes;
    std::uint8_t* get_ptr(std::uint32_t addr) {
        auto i=bytes.find(addr);return i==bytes.end()?nullptr:&i->second;
    }
    std::uint8_t read8(std::uint32_t addr) {return bytes.at(addr);}
    std::uint32_t read32(std::uint32_t addr) {
        std::uint32_t out=0;
        for (unsigned i=0;i<4;++i) out=(out<<8)|read8(addr+i);
        return out;
    }
    void put(std::uint32_t addr,std::uint32_t word) {
        for (unsigned i=0;i<4;++i)
            bytes[addr+i]=std::uint8_t(word>>(24u-i*8u));
    }
};
struct Cpu {
    Mmu mmu;
    std::array<std::uint32_t,32> gpr{};
    std::array<Cr,8> cr{};
    std::uint32_t pc=Root,lr=Root,ctr=7u,msr=0x32u;
    std::uint32_t srr0=0x80007000u,srr1=0x8032u;
    std::uint32_t dispatch_saved_ctx=0;
    std::uint64_t inst_count=100u;
    bool is_running=true,in_callback=false;
};
static void need(bool cond) {
    if (!cond) throw std::runtime_error("frontier path mismatch");
}
static BoundedOrderedFrontierPath traverse(bool eq) {
    Cpu c;
    c.gpr[1]=Stack;c.gpr[2]=0x80021000u;
    c.gpr[13]=0x8070e8e0u;c.gpr[3]=2u;c.gpr[4]=0u;
    c.cr[0].eq=eq;
    for (const auto& row:labels) c.mmu.put(row.pc,row.word);
    c.mmu.put(Stack+8u,0xabcd1234u);
    CallbackFrontierWitness witness(expected);
    BoundedOrderedFrontierPath path;
    need(witness.start(c,Root,labels[0].word,2u,true,true));
    std::uint32_t pc=Root;
    for (unsigned steps=0;steps<27u;++steps) {
        const auto index=(pc-Root)/4u;
        need(index<labels.size());
        const auto word=labels[index].word;
        need(witness.before(c,pc,word,true));
        need(path.observe(pc,labels));
        if (witness.stage()==2u) {
            need(index==24u && witness.visits()==23u);
            need(witness.writes()==3u && witness.ordinal()==3u);
            need(witness.zero_id()==1u);
            need(path.visits()==23u && path.ordinals().back()==24u);
            return path;
        }
        // Model the original-free D-form PPC store's effect between label
        // hooks; the witness validates the exact bytes at the next label.
        if (word==Store) c.mmu.put(Stack+8u,c.gpr[4]);
        if (index==8u&&eq) pc=Root+4u*11u;
        else if (index==10u) pc=Root+4u*13u;
        else pc+=4u;
        ++c.inst_count;
        c.pc=pc;
    }
    throw std::runtime_error("wireless callsite not reached");
}
int main() {
    const auto not_taken=traverse(false);
    const auto taken=traverse(true);
    const auto again=traverse(false);
    need(not_taken.visits()==23u && taken.visits()==23u);
    need(not_taken.ordinals().back()==taken.ordinals().back());
    need(not_taken.same_path(again) && not_taken.digest()==again.digest());
    need(!not_taken.same_path(taken));
    need(not_taken.digest()!=taken.digest());
    std::cout << "FRONTIER_WITNESS_PATH synthetic=1 "
                 "valid_23_visits=2 stores=3 ordinal=3 "
                 "different_23_paths=1 repeated_path_equal=1 original_execution=0\n";
    return 0;
}
