// Exercise the real pinned hardware MMIO and AX mixer with synthetic data.
#include "rt.h"
#include "mem.h"
#include <cstdio>
namespace {
constexpr uint32_t base = 0xCC005000u;
uint32_t read(int off) { return ppc_mmio_read(base + off, 2); }
void write(int off, uint32_t v) { ppc_mmio_write(base + off, v, 2); }
void send(uint32_t v) { write(0, v >> 16); write(2, v & 0xFFFF); }
bool receive(uint32_t expected) {
    uint32_t hi = read(4);
    if (!(hi & 0x8000)) return false;
    return ((hi << 16) | read(6)) == expected;
}
bool boot() {
    if (!receive(0x8071FEEDu)) return false;
    // Same ten-mail ROM boot handshake; synthetic task metadata only.
    const uint32_t mails[] = {0x80F3A001, 0x80010000, 0x80F3C002, 0x100,
        0x80F3A002, 0, 0x80F3B002, 0, 0x80F3D001, 0};
    for (auto v : mails) { send(v); if (read(0) & 0x8000) return false; }
    if (!receive(0xDCD10000u) || !(read(0xA) & 0x80)) return false;
    write(0xA, read(0xA) | 0x80);
    return true;
}
bool mix() {
    st16(0x80010000u, 0x000Eu); // Wii AX END, no voice data.
    send(0xBABE0001u); send(0x80010000u);
    return receive(0xDCD10002u) && !(read(4) & 0x8000);
}
}
int main() {
    if (!mem_init()) return 1;
    write(0xA, 0x804u); write(0xA, 0x800u); // release initial ROM halt
    if (!boot() || !mix()) return 2;
    send(0xCDD10003u); // continue the current AX task
    if (!mix()) return 3;
    send(0xCDD10002u); // terminate the old task, return to ROM
    if ((read(0xA) & 0x80) || !boot()) return 4;
    if (!mix()) return 5;
    send(0xCDD10002u);
    if (!boot() || !mix()) return 6;
    std::puts("UC_DSP_RESTART_TEST boot_cycles=3 mix_cycles=4 passed=1");
    return 0;
}
