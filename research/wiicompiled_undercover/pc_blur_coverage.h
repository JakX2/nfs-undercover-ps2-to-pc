#pragma once
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

namespace uc_blur_coverage {
enum class Mode { original, trace, extend };
// Corrected coverage is the normal PC mode. Explicit research values
// retain the original behavior or read-only trace; unknown values fail closed.
inline Mode parse_mode(const char* s) {
    if(!s || std::strcmp(s,"extend")==0) return Mode::extend;
    if(std::strcmp(s,"trace")==0) return Mode::trace;
    return Mode::original;
}
inline Mode mode() {
    static const Mode m=parse_mode(std::getenv("UC_PC_BLUR_COVERAGE"));
    return m;
}
// Keep the normal coverage correction independent of detailed research logs.
inline bool trace_enabled(Mode m) {
    static const bool enabled=[] {
        const char* s=std::getenv("UC_PC_BLUR_TRACE");
        return s && std::strcmp(s,"1")==0;
    }();
    return m==Mode::trace || enabled;
}
// Report the selected mode once; gate-state details are opt-in.
inline void entry(uint32_t original,uint32_t selected) {
    static const bool configured=[] {
        const auto m=mode();
        std::fprintf(stderr,"UC_BLUR_MODE mode=%s\n",m==Mode::extend?"extend":m==Mode::trace?"trace":"original");
        return true;
    }();
    (void)configured;
    if(mode()==Mode::original || !trace_enabled(mode())) return;
    const unsigned bit=1u<<((original==2?2u:0u)|(selected==2?1u:0u));
    static std::atomic<unsigned> seen{0};
    if(!(seen.fetch_or(bit,std::memory_order_relaxed)&bit))
        std::fprintf(stderr,"UC_BLUR_GATE original=%u selected=%u\n",unsigned(original),unsigned(selected));
}
inline void rejected(Mode m,unsigned reason,uint32_t view,uint32_t effect,uint32_t detail=0) {
    if(!trace_enabled(m)) return;
    static std::atomic<unsigned> seen{0};
    const unsigned bit=1u<<reason;
    if(!(seen.fetch_or(bit,std::memory_order_relaxed)&bit))
        std::fprintf(stderr,"UC_BLUR_REJECT reason=%u view=%08X effect=%u detail=%u\n",reason,unsigned(view),unsigned(effect),unsigned(detail));
}
inline bool ram(uint32_t p,uint32_t n) {
    return !(p&3u) && ((p>=0x80000000u && p<0x81800000u && n<=0x81800000u-p) ||
        (p>=0x90000000u && p<0x94000000u && n<=0x94000000u-p));
}
inline float as_float(uint32_t n) { float v; std::memcpy(&v,&n,4); return v; }
inline uint32_t bits(float v) { uint32_t n; std::memcpy(&n,&v,4); return n; }
struct Rect { float l,t,r,b; };
inline bool expand(Rect q,Rect target,Rect& out) {
    for(float v:{q.l,q.t,q.r,q.b,target.l,target.t,target.r,target.b})
        if(!std::isfinite(v)) return false;
    if(target.l<0 || target.t<0 || target.r>1024 || target.b>1024 ||
        target.r-target.l<400 || target.b-target.t<300 || q.r<=q.l || q.b<=q.t) return false;
    if(std::fabs(q.l-target.l)>48 || std::fabs(q.t-target.t)>48 ||
        std::fabs(q.r-target.r)>48 || std::fabs(q.b-target.b)>48) return false;
    out={std::min(q.l,target.l),std::min(q.t,target.t),std::max(q.r,target.r),std::max(q.b,target.b)};
    return out.l!=q.l || out.t!=q.t || out.r!=q.r || out.b!=q.b;
}
struct Saved {
    uint32_t poly=0;
    std::array<uint32_t,8> xy{};
    template<class W> void restore(W write) const {
        if(!poly) return;
        for(unsigned i=0;i<4;++i) for(unsigned j=0;j<2;++j)
            write(poly+16*i+4*j,xy[2*i+j]);
    }
};
inline void report(Mode m,uint32_t stage,uint32_t sub,Rect q,Rect t,uint32_t feedback,bool changed) {
    if(trace_enabled(m)) {
        static std::atomic<unsigned> samples{0};
        unsigned n=samples.load(std::memory_order_relaxed);
        while(n<24 && !samples.compare_exchange_weak(n,n+1,std::memory_order_relaxed)) {}
        if(n<24) std::fprintf(stderr,"UC_BLUR_QUAD stage=%u sub=%u feedback=%u quad=%.2f,%.2f,%.2f,%.2f target=%.2f,%.2f,%.2f,%.2f extended=%u\n",
            unsigned(stage),unsigned(sub),unsigned(feedback),q.l,q.t,q.r,q.b,t.l,t.t,t.r,t.b,unsigned(changed));
    }
    if(changed) {
        static const bool logged=[] { std::fprintf(stderr,"UC_BLUR_COVERAGE applied\n"); return true; }();
        (void)logged;
    }
}
// Primary view, original motion-blur draw only. Temporarily alter XY, never
// texture coordinates, alpha, Z, capture size, or persistent guest state.
template<class R,class W>
inline Saved before(Mode m,uint32_t view,uint32_t poly,uint32_t effect,uint32_t stage,uint32_t sub,R read,W write) {
    Saved s;
    if(m==Mode::original) return s;
    if(effect!=103) { rejected(m,0,view,effect); return s; }
    if(!ram(view,84) || !ram(poly,144)) { rejected(m,1,view,effect); return s; }
    const uint32_t id=read(view+8);
    if(id!=1) { rejected(m,2,view,effect,id); return s; }
    const uint32_t target=read(view+80);
    if(!ram(target,40)) { rejected(m,3,view,effect,target); return s; }
    const uint32_t x=read(target+12),y=read(target+16),w=read(target+20),h=read(target+24);
    if(x>1024 || y>1024 || w>1024 || h>1024) { rejected(m,4,view,effect); return s; }
    const Rect t{float(x),float(y),float(x+w),float(y+h)};
    std::array<float,8> v{};
    for(unsigned i=0;i<4;++i) for(unsigned j=0;j<2;++j) {
        s.xy[2*i+j]=read(poly+16*i+4*j);
        v[2*i+j]=as_float(s.xy[2*i+j]);
    }
    const Rect q{v[0],v[1],v[2],v[5]};
    const uint32_t feedback=read(0x8070b7b0u);
    Rect out{};
    const bool rectangular=v[2]==v[4] && v[5]==v[7] && v[0]==v[6] && v[1]==v[3];
    const bool changed=m==Mode::extend && rectangular && sub==0 &&
        read(0x8070b6dcu)==target && read(0x8070b7b8u)==0 && expand(q,t,out);
    report(m,stage,sub,q,t,feedback,changed);
    if(!changed) return s;
    s.poly=poly;
    const std::array<float,8> next{out.l,out.t,out.r,out.t,out.r,out.b,out.l,out.b};
    for(unsigned i=0;i<4;++i) for(unsigned j=0;j<2;++j)
        write(poly+16*i+4*j,bits(next[2*i+j]));
    return s;
}
} // namespace uc_blur_coverage
