// Undercover Wii, RX9E69: SDK KPADStatus stride verified in original
// KPADiRead and GameDevice::PollDevice. Keep the upstream WPAD/KPAD
// implementations, selecting the original title's buffer extent.
#include "rt.h"
namespace {
void install_undercover() {
    wpad_set_kpad_status_size(0xB0u);
    rt_log("UC_KPAD_STATUS_SIZE bytes=176");
}
RtGameLayer undercover_layer("Undercover RX9E69", install_undercover);
}
