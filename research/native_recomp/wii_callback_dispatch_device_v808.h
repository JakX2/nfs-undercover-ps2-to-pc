#pragma once
#include "wii_postack_transfer_device_v771.h"
#ifndef UNDERCOVER_WII_GUEST_ONLY_DISPATCH
#define UNDERCOVER_WII_GUEST_ONLY_DISPATCH 0
#endif
static_assert(UNDERCOVER_WII_GUEST_ONLY_DISPATCH == 0 ||
              UNDERCOVER_WII_GUEST_ONLY_DISPATCH == 1,
              "unknown native dispatch guest tick policy");
namespace undercover::wii {
// The callback bctrl returns to the host dispatcher. V438 emits no
// guest instruction at this edge; legacy generated code counted one.
// A completed, already held SI transfer may be observed without advancing
// its instruction-clock witness. The surrounding callback witness checks
// the outer poll and entry, and prevents duplicate callback admission.
inline bool observe_completed_callback_dispatch(PostAckTransferDevice& device,const uint64_t& tick){
    if(device.stage()!=2||device.follow_stage()!=3||device.pending())return false;
    if constexpr (UNDERCOVER_WII_GUEST_ONLY_DISPATCH == 1)
        return device.held(tick); // host-only edge: never consume a guest tick
    else
        return device.after_return_at(tick)&&device.held(tick);
}
}
