#include "wii_bounded_ack_call_route_v956.h"
#include <iostream>
#include <stdexcept>
using namespace undercover::wii;
constexpr uint32_t H=0x80004000u,S=H+0x100u,N=H+0x200u;
constexpr uint32_t Mtmsr=0x7c600124u,Nop=0x60000000u,Blr=0x4e800020u;
constexpr std::array<AckCallSpan,3> spans{{{H,H+16u},{S,S+16u},{N,N+16u}}};
constexpr std::array<AckCallEdge,2> edges{{{H,S},{S,N}}};
constexpr std::array<AckMsrSite,2> sites{{{N,Mtmsr},{N+4u,Mtmsr}}};
constexpr uint32_t bl(uint32_t from,uint32_t to){
    return 0x48000001u|((to-from)&0x03fffffcu);
}
struct Cpu{
    uint32_t pc=H,lr=0,msr=0x32u,dispatch_saved_ctx=0;
    bool is_running=true,in_callback=false;
    std::array<uint32_t,32> gpr{};
};
static void need(bool ok){if(!ok)throw std::runtime_error("V975 site census");}
int main(){
    // This is a deliberately corrupt original-free instruction schedule.
    // Two MSR writes occur, but both come from the same authorized site.
    Cpu c;c.gpr[1]=0x80008000u;c.gpr[3]=c.msr;
    BoundedAckCallRoute route;
    need(route.begin(c,spans,edges,sites));
    need(route.before(c,H,bl(H,S)));
    c.pc=S;c.lr=H+4u;need(route.entry(c,S));
    need(route.before(c,S,bl(S,N)));
    c.pc=N;c.lr=S+4u;need(route.entry(c,N));
    need(route.before(c,N,Mtmsr));
    need(route.before(c,N+4u,Nop));
    need(route.before(c,N,Mtmsr));
    need(route.before(c,N+4u,Nop));
    need(route.before(c,N+8u,Blr));
    need(route.before(c,S+4u,Nop));
    c.lr=H+4u;need(route.before(c,S+8u,Blr));
    need(route.before(c,H+4u,Nop));
    need(route.entries()==2u&&route.returns()==2u&&route.depth()==0u);
    need(route.edge_visits(0u)==1u&&route.edge_visits(1u)==1u);
    need(route.edge_visits(2u)==0u&&route.edge_mask()==0x03u);
    need(route.msr_writes()==2u&&route.msr_mask()==0x01u);
    need(route.msr_visits(0u)==2u&&route.msr_visits(1u)==0u);
    need(route.msr_visits(2u)==0u&&route.can_poll());
    std::cout<<"V975_SITE_CENSUS repeated_site=2 missing_site=0 "
                "writes=2 mask=1 original_execution=0\n";
}
