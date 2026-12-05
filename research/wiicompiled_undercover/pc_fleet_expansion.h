#pragma once
#include <cstdint>

namespace uc_car_lod {
// RX9E69 type table and owner-private, raw-name-verified body records.
// These are candidate IDs, not proof of runtime model availability.
inline constexpr uint32_t extra_traffic_body_hash(uint32_t type) {
    switch (type) {
        case 49: return 0x3650d6d6u; // TRAF4DSEDB
        case 52: return 0x71911077u; // TRAF4DSEDC
        case 60: return 0xcb19f94du; // TRAFPICKUPA
        default: return 0;
    }
}
inline constexpr bool extra_ai_b_type(uint32_t type) {
    return type==3 || type==13 || type==31 || type==37;
}

// ReadSlot(slot,lod) returns the existing SlotModel shape (hash,state,solid).
// ReadFlags(slot,lod) returns the raw model pointer's low two bits.
// Reject invalid/unbound models and preserve both coverage and drawability.
template<class ReadSlot,class ReadFlags>
bool extra_traffic_covers(unsigned higher,unsigned lower,ReadSlot slot,ReadFlags flags) {
    if (higher>=3 || lower>=3 || higher>=lower) return false;
    bool any=false;
    for (unsigned i=0;i<90;++i) {
        const auto h=slot(i,higher),l=slot(i,lower);
        if ((h.state!=0 && h.state!=3) || (l.state!=0 && l.state!=3)) return false;
        if (l.state==3) {
            any=true;
            if (h.state!=3 || !h.solid || !l.solid) return false;
            if (!(flags(i,lower)&1u) && (flags(i,higher)&1u)) return false;
        }
        if (h.state==3 && !h.solid) return false;
    }
    return any;
}

// The caller has already checked the exact widened ride/car range.
// Keep the effective original C minimum inside Render. Incoming indices
// are therefore original; change only the near body, not the tire index.
template<class ReadSlot,class ReadFlags>
uint32_t extra_traffic_body(uint32_t type,uint32_t body,uint32_t tire,
        uint32_t bucket,uint32_t force_body,uint32_t force_tire,ReadSlot slot,ReadFlags flags) {
    const uint32_t base=extra_traffic_body_hash(type);
    if (!base || body!=2 || tire<2 || tire>4 || bucket!=0 ||
            force_body!=0xffffffffu || force_tire!=0xffffffffu) return body;
    const auto b=slot(23,1),c=slot(23,2);
    if (b.state!=3 || c.state!=3 || b.hash!=base+1 || c.hash!=base+2 ||
            !b.solid || !c.solid || b.solid==c.solid || ((flags(23,1)|flags(23,2))&1u)) return body;
    for (unsigned wheel=84;wheel<=85;++wheel) {
        const auto w=slot(wheel,2);
        if (w.state!=3 || !w.solid) return body;
    }
    if (!extra_traffic_covers(1,2,slot,flags)) return body;
    const auto a=slot(23,0);
    if (a.state==3 && a.hash==base && a.solid && a.solid!=b.solid && a.solid!=c.solid &&
            !(flags(23,0)&1u) && extra_traffic_covers(0,1,slot,flags) && extra_traffic_covers(0,2,slot,flags)) return 0;
    return 1;
}
} // namespace uc_car_lod
