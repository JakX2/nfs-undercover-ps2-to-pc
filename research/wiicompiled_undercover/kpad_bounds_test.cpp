// Exercise the actual WiiKit KPAD hook with a synthetic guest buffer.
#include "rt.h"
#include "mem.h"
#include <cstdio>
#include <cstring>
extern const PPCHook g_ppc_hooks[];
namespace {
constexpr uint32_t buffer = 0x80010020u;
constexpr uint32_t expected = 0xB0u;
constexpr uint32_t old_size = 0xF0u;
constexpr uint8_t sentinel = 0xA5;
void reset_buffer() { std::memset(host(buffer - 16), sentinel, old_size + 32); }
bool untouched(uint32_t begin, uint32_t end) {
    for (uint32_t a = begin; a < end; ++a) if (ld8(a) != sentinel) return false;
    return true;
}
bool read_sample(PPCFunc hook) {
    PPCContext c{};
    c.r[3] = 0; c.r[4] = buffer; c.r[5] = 1;
    hook(c);
    return c.r[3] == 1;
}
}
int main() {
    if (!mem_init()) return 1;
    wpad_install();
    PPCFunc hook = nullptr;
    for (auto h = g_ppc_hooks; h->name; ++h)
        if (std::strcmp(h->name, "KPADRead") == 0) hook = *h->slot;
    if (!hook) return 2;
    // Reproduce the old HLE's actual 64-byte excess in a safe canary allocation.
    wpad_set_kpad_status_size(old_size);
    reset_buffer();
    if (!read_sample(hook) || untouched(buffer + expected, buffer + old_size)) return 3;
    // Invoke the same game layer used by the real runtime.
    rt_game_install();
    reset_buffer();
    if (!read_sample(hook) || !untouched(buffer - 16, buffer) ||
        !untouched(buffer + expected, buffer + old_size + 16) ||
        untouched(buffer, buffer + expected)) return 4;
    std::puts("UC_KPAD_BOUNDS old_overwrite_reproduced=1 fixed_canaries_intact=1");
    return 0;
}
