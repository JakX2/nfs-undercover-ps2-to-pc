#pragma once
#include <cstdint>

namespace uc_car_lod {
// RX9E69 original part enum: DAMAGE_BODY is regular slot 2.
// COPMIDSIZE damage0/damage1 B/C pairs, verified by decoding the
// owner-private original geometry records and matching their names.
inline constexpr unsigned police_damage_body_slot = 2;

template<class Slot>
inline bool police_damage_body_distinct(uint32_t type, uint32_t raw_b,
        uint32_t raw_c, const Slot& b, const Slot& c) {
    // The original regular draw loop skips bit-0-tagged model pointers.
    if (type != 72 || !raw_b || !raw_c || ((raw_b | raw_c) & 1u) ||
            b.state != 3 || c.state != 3 || !b.solid || !c.solid ||
            b.solid == c.solid) return false;
    return (b.hash == 0x4b103019u && c.hash == 0x4b10301au) ||
           (b.hash == 0x375204fau && c.hash == 0x375204fbu);
}
} // namespace uc_car_lod
