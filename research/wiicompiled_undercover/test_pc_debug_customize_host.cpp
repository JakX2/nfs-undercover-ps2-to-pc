#include "pc_debug_customize.h"
void request_debug_customize(bool enabled) {
    uc_pc_debug_customize_requested.store(enabled,std::memory_order_relaxed);
}
