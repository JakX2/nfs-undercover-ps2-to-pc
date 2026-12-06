#pragma once
// Experimental RX9E69 vehicle detail policy. All guest accesses are bounded.
#include <atomic>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <initializer_list>
#include "pc_settings.h"
#include "pc_police_body.h"
#include "pc_fleet_expansion.h"
#include "pc_quality_route.h"

namespace uc_car_lod {

inline Mode mode() {
    static const Mode value = [] {
        const char* s = std::getenv("UC_PC_CAR_LOD");
        if (!s && uc_pc_settings.vehicle_detail_high) return Mode::traffic_a_all;
        if (s && std::strcmp(s, "player-a") == 0) return Mode::player_a;
        if (s && std::strcmp(s, "traffic-b") == 0) return Mode::traffic_b;
        if (s && std::strcmp(s, "traffic-a") == 0) return Mode::traffic_a;
        if (s && std::strcmp(s, "traffic-a-all") == 0) return Mode::traffic_a_all;
        if (s && std::strcmp(s, "ai-b-pilot") == 0) return Mode::ai_b_pilot;
        if (s && std::strcmp(s, "ai-b-known") == 0) return Mode::ai_b_known;
        if (s && std::strcmp(s, "ai-a-pilot") == 0) return Mode::ai_a_pilot;
        if (s && std::strcmp(s, "police-b-pilot") == 0) return Mode::police_b_pilot;
        if (s && std::strcmp(s, "traffic-a-extra") == 0) return Mode::traffic_a_extra;
        if (s && std::strcmp(s, "ai-b-expanded") == 0) return Mode::ai_b_expanded;
        if (s && std::strcmp(s, "quality-combined") == 0) return Mode::quality_combined;
        if (s && std::strcmp(s, "trace") == 0) return Mode::trace;
        return Mode::original;
    }();
    return value;
}
// The normal high-detail policy must not perform diagnostic model surveys.
inline bool detail_trace_enabled(Mode m) {
    static const bool enabled=[] {
        const char* s=std::getenv("UC_PC_CAR_LOD_TRACE");
        return s && std::strcmp(s,"1")==0;
    }();
    return m==Mode::trace || enabled;
}
inline bool ram(uint32_t a, uint32_t n) {
    return !(a & 3u) && ((a >= 0x80000000u && a < 0x81800000u && n <= 0x81800000u-a) ||
                         (a >= 0x90000000u && a < 0x94000000u && n <= 0x94000000u-a));
}
template<class Read> Mode quality_car_mode(Mode m,uint32_t car,Read read) {
    if (m!=Mode::quality_combined) return m;
    if (!ram(car,0x6cd4)) return Mode::original;
    const uint32_t ride=read(car+0x3f0);
    if (!ram(ride,0x47c)) return Mode::original;
    return quality_route(m,read(ride),read(ride+0x478));
}
struct Ranges { uint32_t primary_min, primary_max, alt_min, alt_max; };
inline bool b_only(Ranges r) {
    return r.primary_min==1 && r.primary_max==1 && r.alt_min==1 && r.alt_max==1;
}
inline bool ab(Ranges r) {
    return r.primary_min==0 && r.primary_max==1 && r.alt_min==0 && r.alt_max==1;
}
inline bool traffic_range(Ranges r, uint32_t min) {
    return r.primary_min==min && r.primary_max==4 && r.alt_min==min && r.alt_max==4;
}
inline bool traffic_type(uint32_t type) {
    // Initial Windows trace: all six used the original C..E range.
    switch (type) { case 47: case 48: case 50: case 51: case 62: case 63: return true; default: return false; }
}
inline bool traffic_enabled(Mode m) { return m==Mode::traffic_b || m==Mode::traffic_a || m==Mode::traffic_a_all || m==Mode::traffic_a_extra; }
inline bool traffic_target(Mode m,uint32_t type) {
    return traffic_enabled(m) && (m==Mode::traffic_a_extra ? extra_traffic_body_hash(type)!=0 : traffic_type(type));
}
// Preserve the single-type A pilot; all-six A remains separately opt-in.
inline uint32_t traffic_min(Mode m, uint32_t type) {
    return (m==Mode::traffic_a_all && traffic_type(type)) || (m==Mode::traffic_a && type==48) ||
        (m==Mode::traffic_a_extra && extra_traffic_body_hash(type)) ? 0u : 1u;
}
template<class Read> Ranges ranges(uint32_t ride, Read read) {
    return {read(ride+8),read(ride+12),read(ride+16),read(ride+20)};
}
// Six observed usage-2 configurations. Keep the original one-type pilot.
inline bool ai_b_enabled(Mode m) { return m==Mode::ai_b_pilot || m==Mode::ai_b_known || m==Mode::ai_b_expanded; }
inline bool ai_b_known_type(uint32_t type) {
    switch (type) { case 4: case 9: case 18: case 22: case 26: case 30: return true; default: return false; }
}
inline bool ai_b_target(Mode m,uint32_t type,uint32_t usage) {
    return usage==2 && ((m==Mode::ai_b_pilot && type==18) || (m==Mode::ai_b_known && ai_b_known_type(type)) ||
        (m==Mode::ai_b_expanded && (ai_b_known_type(type) || extra_ai_b_type(type))));
}
inline bool ai_b_range(Ranges r, uint32_t min) {
    return r.primary_min==min && r.primary_max==4 && r.alt_min==1 && r.alt_max==4;
}
inline bool police_b_target(Mode m,uint32_t type,uint32_t usage) {
    return m==Mode::police_b_pilot && type==72 && usage==3;
}
inline bool police_b_range(Ranges r,uint32_t min) {
    return r.primary_min==min && r.primary_max==3 && r.alt_min==1 && r.alt_max==3;
}
inline bool ai_a_target(Mode m,uint32_t type,uint32_t usage) {
    return m==Mode::ai_a_pilot && type==18 && usage==2;
}
// Preserve unrelated usages, special car classes and the maximum LOD.
// Apply before the original loader collects model hashes.
template<class Read, class Write>
bool expand(Mode m, uint32_t ride, uint32_t info, Read read, Write write) {
    if (m == Mode::original || !ram(ride,0x47c)) return false;
    const uint32_t usage=read(ride+0x478), type=read(ride);
    m=quality_route(m,type,usage);
    if (m==Mode::original) return false;
    const uint32_t category=ram(info,0x98)?read(info+0x94):0xffffffffu;
    const auto r=ranges(ride,read);
    const bool player=m==Mode::player_a && usage==0 && type!=0xffffffffu && category==0 && b_only(r);
    const bool traffic=traffic_target(m,type) && usage==4 && category==2 && traffic_range(r,2);
    const bool ai=ai_b_target(m,type,usage) && category==0 && ai_b_range(r,2);
    const bool police=police_b_target(m,type,usage) && category==1 && police_b_range(r,2);
    const bool ai_a=ai_a_target(m,type,usage) && category==0 && ai_b_range(r,2);
    const bool change=player || traffic || ai || police || ai_a;
    if (ai_a) write(ride+8,0); // Keep the alternate minimum at B.
    else if (ai || police) write(ride+8,1); // Alternate range already starts at B.
    else if (change) { const uint32_t min=traffic?traffic_min(m,type):0u; write(ride+8,min); write(ride+16,min); }
    if (!detail_trace_enabled(m)) return change;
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
template<class Read> Models inspect(uint32_t car, Read read, unsigned higher=0, unsigned lower=1) {
    Models m;
    if (!ram(car,0x6cd4) || higher>=5 || lower>=5) { m.valid=false; return m; }
    for (unsigned slot=0; slot<90; ++slot) {
        const uint32_t addr=car+0x48c0+20*slot;
        const uint32_t a=read(addr+4*higher)&~3u, b=read(addr+4*lower)&~3u;
        if ((a && !ram(a,16)) || (b && !ram(b,16))) { m.valid=false; return m; }
        const bool has_a=a && ram(read(a+12),4), has_b=b && ram(read(b+12),4);
        if ((a && !has_a) || (b && !has_b)) { m.valid=false; return m; }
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
// Bounded diagnostic only: regular slot identities are not yet wheel identities.
// Status values in the trace: 0 absent, 1 invalid model, 2 unbound solid,
// 3 bound solid in RAM, 4 invalid solid address.
struct SlotModel { uint32_t hash=0; unsigned state=0; uint32_t solid=0; };
template<class Read> SlotModel slot_model(uint32_t addr, Read read) {
    if (!ram(addr,4)) return {0,1};
    const uint32_t model=read(addr)&~3u;
    if (!model) return {};
    if (!ram(model,16)) return {0,1};
    const uint32_t hash=read(model+8), solid=read(model+12);
    return {hash,solid==0?2u:ram(solid,4)?3u:4u,solid};
}
struct SlotTraceState { std::atomic<bool> seen[64]{}; };
template<class Read, class Emit> bool sample_regular_slots(SlotTraceState& state,
        uint32_t type, uint32_t car, Read read, Emit emit) {
    if (!traffic_type(type) || !ram(car,0x6cd4)) return false;
    if (state.seen[type].exchange(true,std::memory_order_relaxed)) return false;
    for (unsigned slot=0;slot<90;++slot) {
        const uint32_t addr=car+0x48c0+20*slot;
        const auto a=slot_model(addr,read), b=slot_model(addr+4,read), c=slot_model(addr+8,read);
        if (a.state || b.state || c.state) emit(slot,a,b,c);
    }
    return true;
}
inline bool slot_trace_enabled() {
    static const bool enabled=[] {
        const char* s=std::getenv("UC_PC_CAR_SLOT_TRACE");
        return s && std::strcmp(s,"1")==0;
    }();
    return enabled;
}
template<class Read> void trace_near_slots(uint32_t type, uint32_t car, Read read) {
    static SlotTraceState state;
    sample_regular_slots(state,type,car,read,[type](unsigned slot,SlotModel a,SlotModel b,SlotModel c) {
        std::fprintf(stderr,"UC_CAR_SLOT type=%u slot=%u state=%u/%u/%u hash=%08X/%08X/%08X\n",
            unsigned(type),slot,a.state,b.state,c.state,unsigned(a.hash),unsigned(b.hash),unsigned(c.hash));
    });
}
// Read-only survey of non-traffic usages. Usage values are not role labels.
inline bool ai_trace_enabled() {
    static const bool enabled=[] {
        const char* s=std::getenv("UC_PC_CAR_AI_TRACE");
        return s && std::strcmp(s,"1")==0;
    }();
    return enabled;
}
struct AiTraceState { std::atomic<uint32_t> seen[128]{}; };
struct AiSample {
    uint32_t type,usage,body,tire,cap;
    Ranges range;
    TrafficModels models;
    SlotModel wheels[2][3];
};
template<class Read, class Emit> bool sample_ai(AiTraceState& state,uint32_t car,
        uint32_t body,uint32_t tire,Read read,Emit emit) {
    if (!ram(car,0x6cd4) || body>4 || tire>4) return false;
    const uint32_t ride=read(car+0x3f0);
    if (!ram(ride,0x47c)) return false;
    const uint32_t type=read(ride), usage=read(ride+0x478);
    if (type>=0xffffu || usage<1 || usage>3) return false;
    const uint32_t key=((type+1)<<8)|(usage<<6)|(body<<3)|tire;
    unsigned slot=(key^(key>>7))&127u;
    for (unsigned probe=0;probe<128;++probe,slot=(slot+1)&127u) {
        uint32_t previous=0;
        if (state.seen[slot].compare_exchange_strong(previous,key,std::memory_order_relaxed)) {
            AiSample s{type,usage,body,tire,read(ride+0x2c),ranges(ride,read),traffic_models(car,read),{}};
            for(unsigned wheel=0;wheel<2;++wheel)
                for(unsigned lod=0;lod<3;++lod)
                    s.wheels[wheel][lod]=slot_model(car+0x48c0+20*(84+wheel)+4*lod,read);
            emit(s);
            return true;
        }
        if (previous==key) return false;
    }
    return false;
}
template<class Read> void trace_ai(uint32_t car,uint32_t body,uint32_t tire,Read read) {
    static AiTraceState state;
    sample_ai(state,car,body,tire,read,[](const AiSample& s) {
        const auto& r=s.range;
        std::fprintf(stderr,"UC_CAR_AI type=%u usage=%u body=%u tire=%u cap=%u range=%u:%u/%u:%u bound_A=%u bound_B=%u bound_C=%u valid=%u\n",
            unsigned(s.type),unsigned(s.usage),unsigned(s.body),unsigned(s.tire),unsigned(s.cap),
            unsigned(r.primary_min),unsigned(r.primary_max),unsigned(r.alt_min),unsigned(r.alt_max),
            s.models.bound[0],s.models.bound[1],s.models.bound[2],unsigned(s.models.valid));
        for(unsigned wheel=0;wheel<2;++wheel) {
            const auto* w=s.wheels[wheel];
            std::fprintf(stderr,"UC_CAR_AI_WHEEL type=%u usage=%u slot=%u state=%u/%u/%u hash=%08X/%08X/%08X\n",
                unsigned(s.type),unsigned(s.usage),84+wheel,w[0].state,w[1].state,w[2].state,
                unsigned(w[0].hash),unsigned(w[1].hash),unsigned(w[2].hash));
        }
    });
}
// Exact runtime guard for a widened traffic range. Keep the original table
// selection at 803D4430 (the original branch tests min==2).
template<class Read> bool widened_traffic(Mode m, uint32_t car, Read read) {
    m=quality_car_mode(m,car,read);
    if (!traffic_enabled(m) || !ram(car,0x6cd4) || read(car+0x6cd0)!=4) return false;
    const uint32_t ride=read(car+0x3f0);
    if (!ram(ride,0x47c) || read(ride+0x478)!=4) return false;
    const uint32_t type=read(ride), min=traffic_min(m,type);
    return traffic_target(m,type) && read(car+0x6ccc)==min && traffic_range(ranges(ride,read),min);
}
// Keep the original effective C minimum inside Render for the B-residency pilot.
template<class Read> bool widened_ai_b(Mode m,uint32_t car,Read read) {
    if (!ai_b_enabled(m) || !ram(car,0x6cd4) || read(car+0x6ccc)!=1 || read(car+0x6cd0)!=4) return false;
    const uint32_t ride=read(car+0x3f0);
    return ram(ride,0x47c) && ai_b_target(m,read(ride),read(ride+0x478)) && ai_b_range(ranges(ride,read),1);
}
template<class Read> bool widened_police_b(Mode m,uint32_t car,Read read) {
    if (m!=Mode::police_b_pilot || !ram(car,0x6cd4) || read(car+0x6ccc)!=1 || read(car+0x6cd0)!=3) return false;
    const uint32_t ride=read(car+0x3f0);
    return ram(ride,0x47c) && police_b_target(m,read(ride),read(ride+0x478)) && police_b_range(ranges(ride,read),1);
}
template<class Read> bool widened_ai_a(Mode m,uint32_t car,Read read) {
    if (m!=Mode::ai_a_pilot || !ram(car,0x6cd4) || read(car+0x6ccc)!=0 || read(car+0x6cd0)!=4) return false;
    const uint32_t ride=read(car+0x3f0);
    return ram(ride,0x47c) && ai_a_target(m,read(ride),read(ride+0x478)) && ai_b_range(ranges(ride,read),0);
}
template<class Read> uint32_t render_min(Mode m,uint32_t car,Read read) {
    m=quality_car_mode(m,car,read);
    return ((m==Mode::traffic_a_extra && widened_traffic(m,car,read)) || widened_ai_b(m,car,read) ||
        widened_police_b(m,car,read) || widened_ai_a(m,car,read))?2u:read(car+0x6ccc);
}
// Render uses min + projected-size bucket, so expanding min alone shifts
// every distance band. Reconstruct the original C..E choice, then improve
// only the nearest body band. Tires and explicit debug overrides stay original.
inline uint32_t original_traffic_lod(uint32_t bucket, uint32_t forced) {
    if (forced!=0xffffffffu) {
        const int32_t n=static_cast<int32_t>(forced);
        return n<2?2u:n>4?4u:forced;
    }
    return bucket>=2?4u:2u+bucket;
}
struct Selection { uint32_t body,tire; };
template<class Read> Selection traffic_select(uint32_t car, uint32_t body, uint32_t tire,
        uint32_t body_bucket, uint32_t tire_bucket, uint32_t force_body, uint32_t force_tire,
        Read read, uint32_t min=1) {
    // Leave unexpected/sentinel choices untouched; do not turn an early-out into a draw.
    if (min>1 || body<min || body>4 || tire<min || tire>4) return {body,tire};
    Selection s{original_traffic_lod(body_bucket,force_body),original_traffic_lod(tire_bucket,force_tire)};
    if (body_bucket!=0 || force_body!=0xffffffffu || body!=min) return s;
    const auto models=inspect(car,read,1,2);
    if (!models.valid || !models.b || models.missing || !models.different) return s;
    s.body=1;
    if (min==0) {
        // B must be usable first. Require A to cover B (and transitively C),
        // and to differ from both tiers by at least one regular model hash.
        const auto ab_models=inspect(car,read,0,1);
        if (ab_models.valid && ab_models.b && !ab_models.missing && ab_models.different) {
            const auto ac_models=inspect(car,read,0,2);
            if (ac_models.valid && ac_models.b && !ac_models.missing && ac_models.different) s.body=0;
        }
    }
    return s;
}
// RX9E69 Render uses the primary tire index to address slots 84 and 85.
// First pilot: only the archive- and Windows-confirmed SUV (type 48).
inline bool tire_pilot_enabled() {
    static const bool enabled=[] {
        const char* s=std::getenv("UC_PC_CAR_TIRE_LOD");
        return s && std::strcmp(s,"pilot-b")==0;
    }();
    return enabled;
}
enum class TirePilot : unsigned { cap_rejected, model_rejected, promoted };
template<class Read> TirePilot tire_b_pilot(uint32_t car, uint32_t ride, Read read, uint32_t base=0x751e2f6du) {
    // The later original wheel path clamps the tire index to RideInfo+0x2c.
    if (!ram(ride,0x47c) || !ram(car,0x6cd4)) return TirePilot::cap_rejected;
    const uint32_t cap=read(ride+0x2c);
    if (cap<2 || cap>4) return TirePilot::cap_rejected;
    for (unsigned slot : {84u,85u}) {
        const uint32_t addr=car+0x48c0+20*slot;
        const auto b=slot_model(addr+4,read), c=slot_model(addr+8,read);
        if (b.state!=3 || c.state!=3 || b.hash!=base+1 ||
            c.hash!=base+2 || b.solid==c.solid) return TirePilot::model_rejected;
    }
    return TirePilot::promoted;
}
template<class Read> void trace_tire_pilot(TirePilot result, uint32_t ride, Read read) {
    static std::atomic<unsigned> seen{0};
    const unsigned bit=1u<<static_cast<unsigned>(result);
    if (seen.fetch_or(bit,std::memory_order_relaxed)&bit) return;
    std::fprintf(stderr,"UC_CAR_TIRE type=48 selected=%u cap=%u status=%s\n",
        result==TirePilot::promoted?1u:2u,unsigned(read(ride+0x2c)),
        result==TirePilot::promoted?"promoted":result==TirePilot::cap_rejected?"cap-rejected":"model-rejected");
}
// A may cause the original rear-wheel distance check to substitute B.
// Keep that native path and require both A and its B fallback to be bound.
inline bool tire_a_pilot_enabled() {
    static const bool enabled=[] {
        const char* s=std::getenv("UC_PC_CAR_TIRE_LOD");
        return s && std::strcmp(s,"pilot-a")==0;
    }();
    return enabled;
}
template<class Read> bool tire_a_models(uint32_t car, Read read, uint32_t base=0x751e2f6du) {
    if (!ram(car,0x6cd4)) return false;
    for (unsigned slot : {84u,85u}) {
        const uint32_t addr=car+0x48c0+20*slot;
        const auto a=slot_model(addr,read), b=slot_model(addr+4,read), c=slot_model(addr+8,read);
        if (a.state!=3 || b.state!=3 || c.state!=3 || a.hash!=base ||
            b.hash!=base+1 || c.hash!=base+2 ||
            a.solid==b.solid || a.solid==c.solid || b.solid==c.solid) return false;
    }
    return true;
}
template<class Read> uint32_t tire_a_pilot(uint32_t car, uint32_t ride, Read read) {
    if (!ram(ride,0x47c) || read(ride)!=48 || read(ride+0x478)!=4 ||
        !widened_traffic(Mode::traffic_a_all,car,read) || read(car+0x3f0)!=ride ||
        tire_b_pilot(car,ride,read)!=TirePilot::promoted) return 2;
    return tire_a_models(car,read)?0u:1u;
}
template<class Read> void trace_tire_a(uint32_t selected, uint32_t ride, Read read) {
    static std::atomic<unsigned> seen{0};
    const unsigned bit=1u<<selected;
    if (seen.fetch_or(bit,std::memory_order_relaxed)&bit) return;
    std::fprintf(stderr,"UC_CAR_TIRE_A type=48 selected=%u cap=%u rear_policy=original status=%s\n",
        unsigned(selected),unsigned(read(ride+0x2c)),
        selected==0?"promoted":selected==1?"fallback-b":"fallback-c");
}
// Only types with wheel names matched to both the private archive and runtime.
inline uint32_t known_tire_a_hash(uint32_t type) {
    switch (type) {
        case 47: return 0x89eaf957u;
        case 48: return 0x751e2f6du;
        case 50: return 0x6f765077u;
        case 51: return 0x94e75b43u;
        case 62: return 0x1c089175u;
        case 63: return 0x4b3161a4u;
        default: return 0;
    }
}
inline bool known_tire_a_enabled() {
    static const bool enabled=[] {
        const char* s=std::getenv("UC_PC_CAR_TIRE_LOD");
        return s ? std::strcmp(s,"known-a")==0 : uc_pc_settings.vehicle_detail_high;
    }();
    return enabled;
}
template<class Read> uint32_t tire_a_known(uint32_t car, uint32_t ride, Read read) {
    if (!ram(ride,0x47c) || !widened_traffic(Mode::traffic_a_all,car,read) ||
        read(car+0x3f0)!=ride) return 2;
    const uint32_t base=known_tire_a_hash(read(ride));
    if (!base || tire_b_pilot(car,ride,read,base)!=TirePilot::promoted) return 2;
    return tire_a_models(car,read,base)?0u:1u;
}
template<class Read> void trace_known_tire(uint32_t type, uint32_t selected, uint32_t ride, Read read) {
    if (!known_tire_a_hash(type) || selected>2) return;
    static std::atomic<unsigned> seen[64]{};
    const unsigned bit=1u<<selected;
    if (seen[type].fetch_or(bit,std::memory_order_relaxed)&bit) return;
    std::fprintf(stderr,"UC_CAR_TIRE_KNOWN type=%u selected=%u cap=%u rear_policy=original status=%s\n",
        unsigned(type),unsigned(selected),unsigned(read(ride+0x2c)),
        selected==0?"promoted":selected==1?"fallback-b":"fallback-c");
}
// Inspect the actual configured parts, not a fixed wheel hash for this type.
// Require complete B coverage of C, distinct base or body geometry, and
// both original C wheel slots. Never promote the primary tire index.
template<class Read> Selection ai_b_select(uint32_t car,uint32_t type,uint32_t body,uint32_t tire,
        uint32_t body_bucket,uint32_t force_body,uint32_t force_tire,Read read,bool log=true) {
    Selection s{body,tire};
    if ((!ai_b_known_type(type) && !extra_ai_b_type(type) && type!=72) || !ram(car,0x6cd4) || body!=2 || body_bucket!=0 || tire<2 || tire>(type==72?3u:4u) ||
            force_body!=0xffffffffu || force_tire!=0xffffffffu) return s;
    const auto models=inspect(car,read,1,2);
    bool body_distinct=false;
    for (unsigned slot:{0u,23u}) {
        const uint32_t addr=car+0x48c0+20*slot;
        const auto b=slot_model(addr+4,read),c=slot_model(addr+8,read);
        body_distinct |= b.state==3 && c.state==3 && b.hash!=c.hash && b.solid!=c.solid &&
            (!extra_ai_b_type(type) || !((read(addr+4)|read(addr+8))&1u));
    }
    SlotModel police_b{}, police_c{};
    uint32_t police_raw_b=0,police_raw_c=0;
    bool damage_distinct=false;
    if (type==72) {
        const uint32_t addr=car+0x48c0+20*police_damage_body_slot;
        police_raw_b=read(addr+4); police_raw_c=read(addr+8);
        police_b=slot_model(addr+4,read); police_c=slot_model(addr+8,read);
        damage_distinct=police_damage_body_distinct(type,police_raw_b,police_raw_c,police_b,police_c);
        body_distinct |= damage_distinct;
    }
    bool wheels=true;
    for (unsigned slot:{84u,85u}) wheels &= slot_model(car+0x48c8+20*slot,read).state==3;
    const bool drawable_coverage=!extra_ai_b_type(type) || extra_traffic_covers(1,2,
        [&](unsigned i,unsigned l){return slot_model(car+0x48c0+20*i+4*l,read);},
        [&](unsigned i,unsigned l){return read(car+0x48c0+20*i+4*l)&3u;});
    if (models.valid && models.b && !models.missing && body_distinct && wheels && drawable_coverage) s.body=1;
    static std::atomic<unsigned> seen[73]{};
    const unsigned bit=1u<<s.body;
    if (log && !(seen[type].fetch_or(bit,std::memory_order_relaxed)&bit)) {
        if (type==72)
            std::fprintf(stderr,"UC_CAR_POLICE_BODY type=72 slot=2 state=%u/%u hash=%08X/%08X flags=%u/%u damage_distinct=%u\n",
                police_b.state,police_c.state,unsigned(police_b.hash),unsigned(police_c.hash),
                unsigned(police_raw_b&3u),unsigned(police_raw_c&3u),unsigned(damage_distinct));
        std::fprintf(stderr,"UC_CAR_AI_B type=%u body=%u tire=%u bound_B=%u bound_C=%u missing=%u valid=%u body_distinct=%u wheels_C=%u drawable_coverage=%u\n",
            unsigned(type),unsigned(s.body),unsigned(s.tire),models.a,models.b,models.missing,unsigned(models.valid),unsigned(body_distinct),unsigned(wheels),unsigned(drawable_coverage));
    }
    return s;
}
// Only promote A after B has passed the established body/coverage guards.
// A must cover both B and C; a genuinely distinct base/body slot is required.
template<class Read> Selection ai_a_select(uint32_t car,uint32_t body,uint32_t tire,
        uint32_t body_bucket,uint32_t force_body,uint32_t force_tire,Read read) {
    Selection s{body,tire};
    if (!ram(car,0x6cd4) || body!=2 || body_bucket!=0 || tire<2 || tire>4 ||
            force_body!=0xffffffffu || force_tire!=0xffffffffu) return s;
    s=ai_b_select(car,18,body,tire,body_bucket,force_body,force_tire,read,false);
    const auto ab=inspect(car,read,0,1), ac=inspect(car,read,0,2);
    bool distinct=false;
    for (unsigned slot:{0u,23u}) {
        const uint32_t addr=car+0x48c0+20*slot;
        const auto a=slot_model(addr,read),b=slot_model(addr+4,read),c=slot_model(addr+8,read);
        distinct |= a.state==3 && b.state==3 && c.state==3 && a.hash!=b.hash &&
            a.hash!=c.hash && a.solid!=b.solid && a.solid!=c.solid;
    }
    if (s.body==1 && ab.valid && ac.valid && ab.b && ac.b && !ab.missing && !ac.missing && distinct) s.body=0;
    static std::atomic<unsigned> seen{0};
    const unsigned bit=1u<<s.body;
    if (!(seen.fetch_or(bit,std::memory_order_relaxed)&bit))
        std::fprintf(stderr,"UC_CAR_AI_A type=18 body=%u tire=%u bound_A=%u bound_B=%u bound_C=%u missing_AB=%u missing_AC=%u valid=%u body_distinct=%u\n",
            unsigned(s.body),unsigned(s.tire),ab.a,ab.b,ac.b,ab.missing,ac.missing,unsigned(ab.valid&&ac.valid),unsigned(distinct));
    return s;
}
template<class Read> Selection select(Mode m, uint32_t car, uint32_t body, uint32_t tire, Read read,
        uint32_t body_bucket=0, uint32_t tire_bucket=0,
        uint32_t force_body=0xffffffffu, uint32_t force_tire=0xffffffffu) {
    Selection s{body,tire};
    if (m==Mode::original || !ram(car,0x6cd4)) return s;
    const uint32_t ride=read(car+0x3f0);
    if (!ram(ride,0x47c)) return s;
    const uint32_t usage=read(ride+0x478);
    if (m==Mode::quality_combined) {
        m=quality_route(m,read(ride),usage);
        if (m==Mode::original) return s;
    }
    if (usage==4) {
        if (widened_traffic(m,car,read)) {
            if (m==Mode::traffic_a_extra) {
                const uint32_t type=read(ride);
                auto slot=[&](unsigned i,unsigned l){return slot_model(car+0x48c0+20*i+4*l,read);};
                auto flags=[&](unsigned i,unsigned l){return read(car+0x48c0+20*i+4*l)&3u;};
                s.body=extra_traffic_body(type,body,tire,body_bucket,force_body,force_tire,slot,flags);
                if (body==2 && body_bucket==0 && tire>=2 && tire<=4 &&
                        force_body==0xffffffffu && force_tire==0xffffffffu) {
                    static std::atomic<unsigned> seen[61]{};
                    if (!(seen[type].fetch_or(1u<<s.body,std::memory_order_relaxed)&(1u<<s.body))) {
                        for (unsigned i:{23u,84u,85u}) {
                            const auto a=slot(i,0),b=slot(i,1),c=slot(i,2);
                            std::fprintf(stderr,"UC_CAR_TRAFFIC_EXTRA type=%u body=%u tire=%u slot=%u state=%u/%u/%u hash=%08X/%08X/%08X flags=%u/%u/%u\n",
                                unsigned(type),unsigned(s.body),unsigned(s.tire),i,a.state,b.state,c.state,
                                unsigned(a.hash),unsigned(b.hash),unsigned(c.hash),unsigned(flags(i,0)),unsigned(flags(i,1)),unsigned(flags(i,2)));
                        }
                    }
                }
                if (detail_trace_enabled(m)) trace_traffic(car,ride,s.body,s.tire,read);
                return s;
            }
            s=traffic_select(car,body,tire,body_bucket,tire_bucket,force_body,force_tire,read,traffic_min(m,read(ride)));
            if (m==Mode::traffic_a_all && body_bucket==0 && tire_bucket==0 &&
                    force_body==0xffffffffu && force_tire==0xffffffffu && s.body==0 && s.tire==2 && slot_trace_enabled())
                trace_near_slots(read(ride),car,read);
            if (m==Mode::traffic_a_all && body_bucket==0 && tire_bucket==0 &&
                    force_body==0xffffffffu && force_tire==0xffffffffu && s.body==0 && s.tire==2 &&
                    read(ride)==48 && tire_pilot_enabled()) {
                const auto result=tire_b_pilot(car,ride,read);
                if (result==TirePilot::promoted) s.tire=1;
                trace_tire_pilot(result,ride,read);
            } else if (m==Mode::traffic_a_all && body_bucket==0 && tire_bucket==0 &&
                    force_body==0xffffffffu && force_tire==0xffffffffu && body==0 && tire==0 &&
                    s.body==0 && s.tire==2 && read(ride)==48 && tire_a_pilot_enabled()) {
                s.tire=tire_a_pilot(car,ride,read);
                trace_tire_a(s.tire,ride,read);
            } else if (m==Mode::traffic_a_all && body_bucket==0 && tire_bucket==0 &&
                    force_body==0xffffffffu && force_tire==0xffffffffu && body==0 && tire==0 &&
                    s.body==0 && s.tire==2 && known_tire_a_enabled()) {
                const uint32_t type=read(ride);
                if (known_tire_a_hash(type)) {
                    s.tire=tire_a_known(car,ride,read);
                    if (detail_trace_enabled(m)) trace_known_tire(type,s.tire,ride,read);
                }
            }
        }
        if (detail_trace_enabled(m)) trace_traffic(car,ride,s.body,s.tire,read);
        return s;
    }
    if (widened_ai_b(m,car,read) || widened_police_b(m,car,read)) return ai_b_select(car,read(ride),body,tire,body_bucket,force_body,force_tire,read);
    if (widened_ai_a(m,car,read)) return ai_a_select(car,body,tire,body_bucket,force_body,force_tire,read);
    if (usage!=0) return s;
    // Only the newly widened 0..1 player range, not the original NIS or AI ranges.
    if (m!=Mode::player_a || !ab(ranges(ride,read)) || read(car+0x6ccc)!=0 || read(car+0x6cd0)!=1) return s;
    if (s.tire==0) s.tire=1; // keep the original B tire selection
    if (body!=0) return s; // original distance-based switch to B is retained
    const auto models=inspect(car,read);
    if (!models.valid || !models.b || models.missing || !models.different) s.body=1;
    if (!detail_trace_enabled(m)) return s;
    static std::atomic<unsigned> logs{0};
    if (logs.load(std::memory_order_relaxed)<32 && logs.fetch_add(1,std::memory_order_relaxed)<32)
        std::fprintf(stderr,"UC_CAR_LOD render type=%u A=%u B=%u missing=%u different=%u valid=%u selected=%u\n",
            unsigned(read(ride)),models.a,models.b,models.missing,models.different,unsigned(models.valid),unsigned(s.body));
    return s;
}
} // namespace uc_car_lod
