// Undercover Wii, RX9E69: SDK KPADStatus stride verified in original
// KPADiRead and GameDevice::PollDevice. Keep the upstream WPAD/KPAD
// implementations, selecting the original title's buffer extent.
#include "rt.h"
#include <cstdlib>
#include <cstring>
namespace {
void install_undercover() {
    wpad_set_kpad_status_size(0xB0u);
    rt_log("UC_KPAD_STATUS_SIZE bytes=176");
    // Keep the known-good Wii Remote path unless explicitly requested.
    // Classic input uses the upstream extension state within the 0xB0 buffer.
    const char* classic = std::getenv("UC_CLASSIC_CONTROLLER");
    if (classic && std::strcmp(classic, "1") == 0) {
        wpad_set_classic(true);
        rt_log("UC_INPUT_CLASSIC enabled=1");
    }
}
RtGameLayer undercover_layer("Undercover RX9E69", install_undercover);
}
