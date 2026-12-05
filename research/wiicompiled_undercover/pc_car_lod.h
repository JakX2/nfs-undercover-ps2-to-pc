#pragma once
// Experimental RX9E69 player detail policy. All guest accesses are bounded.
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

namespace uc_car_lod {
enum class Mode { original, trace, player_a };
inline Mode mode() {
    static const Mode value = [] {
        const char* s = std::getenv("UC_PC_CAR_LOD");
        if (s && std::strcmp(s, "player-a") == 0) return Mode::player_a;
        if (s && std::strcmp(s, "trace") == 0) return Mode::trace;
        return Mode::original;
    }();
    return value;
}
inline bool ram(uint32_t a, uint32_t n) {
    return !(a & 3u) && ((a >= 0x80000000u && a < 0x81800000u && n <= 0x81800000u-a) ||
                         (a >= 0x90000000u && a < 0x94000000u && n <= 0x94000000u-a));
}
struct Ranges { uint32_t primary_min, primary_max, alt_min, alt_max; };
inline bool b_only(Ranges r) {
    return r.primary_min==1 && r.primary_max==1 && r.alt_min==1 && r.alt_max==1;
}
inline bool ab(Ranges r) {
    return r.primary_min==0 && r.primary_max==1 && r.alt_min==0 && r.alt_max==1;
}
template<class Read> Ranges ranges(uint32_t ride, Read read) {
    return {read(ride+8),read(ride+12),read(ride+16),read(ride+20)};
}
// Preserve all non-player usages, split-screen/range overrides, special car classes
// and the maximum LOD. Apply before the original loader collects model hashes.
template<class Read, class Write>
bool expand(Mode m, uint32_t ride, uint32_t info, Read read, Write write) {
    if (m == Mode::original || !ram(ride,0x47c)) return false;
    const uint32_t usage=read(ride+0x478), type=read(ride);
    const uint32_t category=ram(info,0x98)?read(info+0x94):0xffffffffu;
    const auto r=ranges(ride,read);
    const bool change=m==Mode::player_a && usage==0 && type!=0xffffffffu && category==0 && b_only(r);
    if (change) { write(ride+8,0); write(ride+16,0); }
    // A busy frontend must not exhaust the traffic initialization log budget.
    static std::atomic<unsigned> logs[9]{};
    auto& count=logs[usage<8?usage:8];
    if (count.load(std::memory_order_relaxed)<32 && count.fetch_add(1,std::memory_order_relaxed)<32)
        std::fprintf(stderr,"UC_CAR_LOD init type=%u usage=%u class=%u ranges=%u:%u/%u:%u expanded=%u\n",
            unsigned(type),unsigned(usage),unsigned(category),unsigned(r.primary_min),unsigned(r.primary_max),
            unsigned(r.alt_min),unsigned(r.alt_max),unsigned(change));
    return change;
}
struct Models { unsigned a=0,b=0,missing=0,different=0; bool valid=true; };
// RefreshParts populates 90 regular part slots, with five model pointers per slot.
// A non-null model is not sufficient: its original eModel must have a bound solid.
template<class Read> Models inspect(uint32_t car, Read read) {
    Models m;
    if (!ram(car,0x6cd4)) { m.valid=false; return m; }
    for (unsigned slot=0; slot<90; ++slot) {
        const uint32_t addr=car+0x48c0+20*slot;
        const uint32_t a=read(addr)&~3u, b=read(addr+4)&~3u;
        if ((a && !ram(a,16)) || (b && !ram(b,16))) { m.valid=false; return m; }
        const bool has_a=a && ram(read(a+12),4), has_b=b && ram(read(b+12),4);
        if (b && !has_b) { m.valid=false; return m; }
        m.a+=has_a; m.b+=has_b; m.missing+=has_b&&!has_a;
        if (has_a && has_b && read(a+8)!=read(b+8)) ++m.different;
    }
    return m;
}
// Read-only evidence for traffic: count regular part models with bound solids.
// A RAM-range check is not proof of geometry validity or of complete part coverage.
struct TrafficModels { unsigned bound[3]{}; bool valid=true; };
template<class Read> TrafficModels traffic_models(uint32_t car, Read read) {
    TrafficModels result;
    if (!ram(car,0x6cd4)) { result.valid=false; return result; }
    for (unsigned slot=0; slot<90; ++slot) {
        for (unsigned lod=0; lod<3; ++lod) {
            const uint32_t model=read(car+0x48c0+20*slot+4*lod)&~3u;
            if (model && !ram(model,16)) { result.valid=false; continue; }
            if (model && ram(read(model+12),4)) ++result.bound[lod];
        }
    }
    return result;
}
template<class Read> void trace_traffic(uint32_t car, uint32_t ride, uint32_t body, uint32_t tire, Read read) {
    const uint32_t type=read(ride);
    if (type>=0x00ffffffu || body>4) return;
    // At most 64 distinct type/LOD records per process, no per-frame mesh scan.
    static std::atomic<uint32_t> seen[64]{};
    const uint32_t key=((type+1)<<3)|body;
    unsigned slot=(key^(key>>6))&63u;
    for (unsigned probe=0; probe<64; ++probe,slot=(slot+1)&63u) {
        uint32_t previous=0;
        if (seen[slot].compare_exchange_strong(previous,key,std::memory_order_relaxed)) {
            const auto m=traffic_models(car,read);
            const auto r=ranges(ride,read);
            std::fprintf(stderr,"UC_CAR_LOD traffic type=%u body=%u tire=%u range=%u:%u/%u:%u bound_A=%u bound_B=%u bound_C=%u valid=%u\n",
                unsigned(type),unsigned(body),unsigned(tire),unsigned(r.primary_min),unsigned(r.primary_max),
                unsigned(r.alt_min),unsigned(r.alt_max),m.bound[0],m.bound[1],m.bound[2],unsigned(m.valid));
            return;
        }
        if (previous==key) return;
    }
}
struct Selection { uint32_t body,tire; };
template<class Read> Selection select(Mode m, uint32_t car, uint32_t body, uint32_t tire, Read read) {
    Selection s{body,tire};
    if (m==Mode::original || !ram(car,0x6cd4)) return s;
    const uint32_t ride=read(car+0x3f0);
    if (!ram(ride,0x47c)) return s;
    const uint32_t usage=read(ride+0x478);
    if (usage==4) {
        trace_traffic(car,ride,body,tire,read);
        return s;
    }
    if (usage!=0) return s;
    // Only the newly widened 0..1 player range, not the original NIS or AI ranges.
    if (m!=Mode::player_a || !ab(ranges(ride,read)) || read(car+0x6ccc)!=0 || read(car+0x6cd0)!=1) return s;
    if (s.tire==0) s.tire=1; // keep the original B tire selection
    if (body!=0) return s; // original distance-based switch to B is retained
    const auto models=inspect(car,read);
    if (!models.valid || !models.b || models.missing || !models.different) s.body=1;
    static std::atomic<unsigned> logs{0};
    if (logs.load(std::memory_order_relaxed)<32 && logs.fetch_add(1,std::memory_order_relaxed)<32)
        std::fprintf(stderr,"UC_CAR_LOD render type=%u A=%u B=%u missing=%u different=%u valid=%u selected=%u\n",
            unsigned(read(ride)),models.a,models.b,models.missing,models.different,unsigned(models.valid),unsigned(s.body));
    return s;
}
} // namespace uc_car_lod
