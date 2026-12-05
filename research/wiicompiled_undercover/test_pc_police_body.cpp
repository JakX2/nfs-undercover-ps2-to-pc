#include "pc_police_body.h"
#include <cassert>
#include <initializer_list>
#include <cstdio>

struct Slot { uint32_t hash; unsigned state; uint32_t solid; };
int main() {
    using namespace uc_car_lod;
    static_assert(police_damage_body_slot == 2);
    unsigned cases = 0, accepted = 0;
    for (uint32_t type = 0; type < 100; ++type)
        for (uint32_t bh : {0x4b103019u, 0x375204fau, 0x4b10301au, 0u})
            for (uint32_t ch : {0x4b10301au, 0x375204fbu, 0x4b103019u, 0u})
                for (unsigned bs = 0; bs < 5; ++bs)
                    for (unsigned cs = 0; cs < 5; ++cs) {
                        const Slot b{bh, bs, 0x80020000}, c{ch, cs, 0x80030000};
                        const bool expected = type == 72 && bs == 3 && cs == 3 &&
                            ((bh == 0x4b103019u && ch == 0x4b10301au) ||
                             (bh == 0x375204fau && ch == 0x375204fbu));
                        const bool got = police_damage_body_distinct(type, 0x80010000, 0x80011000, b, c);
                        assert(got == expected);
                        ++cases; accepted += got;
                    }
    const Slot b{0x4b103019u, 3, 0x80020000}, c{0x4b10301au, 3, 0x80030000};
    assert(police_damage_body_distinct(72, 0x80010002, 0x80011002, b, c));
    assert(!police_damage_body_distinct(72, 0x80010001, 0x80011000, b, c));
    assert(!police_damage_body_distinct(72, 0x80010000, 0x80011001, b, c));
    assert(!police_damage_body_distinct(72, 0, 0x80011000, b, c));
    assert(!police_damage_body_distinct(72, 0x80010000, 0, b, c));
    assert(!police_damage_body_distinct(72, 0x80010000, 0x80011000, b, Slot{c.hash, 3, b.solid}));
    assert(!police_damage_body_distinct(72, 0x80010000, 0x80011000, b, Slot{c.hash, 3, 0}));
    assert(accepted == 2 && cases == 40000);
    std::printf("UC_POLICE_BODY_TEST cases=%u accepted=%u passed=1\n", cases, accepted);
}
