#pragma once
#include <algorithm>
#include <cstdint>

// SDL physical positions, not the controller's printed button labels.
// Matches Undercover's Classic Controller actions. Analog triggers also
// set the digital pedal bits; game-side proportional response is unverified.
struct UcRacingPad { uint32_t buttons; float lt,rt; };
inline UcRacingPad uc_racing_pad(bool south,bool east,bool west,bool north,
                                bool lb,bool rb,float lt,float rt) {
    lt=std::clamp(lt,0.0f,1.0f); rt=std::clamp(rt,0.0f,1.0f);
    uint32_t b=(south?0x10u:0)|(east?0x40u:0)|(west?0x20u:0)|(north?0x08u:0)
        |(lb?0x80u:0)|(rb?0x04u:0)|(lt>0.15f?0x2000u:0)|(rt>0.15f?0x0200u:0);
    return {b,lt,rt};
}
