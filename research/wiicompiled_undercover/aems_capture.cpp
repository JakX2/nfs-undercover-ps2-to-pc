// Optional owner-local capture of relocated AEMS banks. Calls the original
// resolver in full; does not inject memory or skip any guest execution.
#include "rt.h"
#include <cstdlib>
#include <filesystem>
#include <fstream>
namespace {
PPCFunc original_resolver = nullptr;
std::filesystem::path capture_directory;
constexpr uint32_t mem2_begin = 0x90000000u;
constexpr uint32_t mem2_end = 0x94000000u;
constexpr uint32_t max_bank = 16u * 1024u * 1024u;
void capture_resolved(PPCContext& c) {
    uint32_t base = c.r[3];
    original_resolver(c);
    if (base < mem2_begin || base > mem2_end - 0x5cu || (base & 3))
        rt_die("UC_AEMS_CAPTURE_BAD_BASE");
    uint32_t size = ld32(base + 0x14);
    if (ld32(base) != 0x41424B43u || ld32(base+4) != 0x01010202u ||
        size < 0x5cu || size > max_bank || base > mem2_end - size)
        rt_die("UC_AEMS_CAPTURE_BAD_BANK");
    char name[64];
    std::snprintf(name, sizeof name, "bank-%08X.private.bin", base);
    auto path = capture_directory / name;
    if (std::filesystem::is_symlink(path)) rt_die("UC_AEMS_CAPTURE_REDIRECT");
    std::ofstream out(path, std::ios::binary | std::ios::trunc);
    out.write(reinterpret_cast<const char*>(host(base)), size);
    out.close();
    if (!out) rt_die("UC_AEMS_CAPTURE_WRITE_FAILED");
    rt_log("UC_AEMS_CAPTURE bytes=%u", size);
}
void install_capture() {
    const char* dir = std::getenv("UC_AEMS_CAPTURE_DIR");
    if (!dir || !*dir) return;
    capture_directory = std::filesystem::absolute(dir);
    if (!std::filesystem::is_directory(capture_directory)) rt_die("UC_AEMS_CAPTURE_DIRECTORY_REQUIRED");
    original_resolver = ppc_hook("SNDAEMSI_resolvemodulebank__FPQ27AemsDef10ModuleBankPQ27AemsDef15FUNCFIXUPHEADERPci", capture_resolved);
    if (!original_resolver) rt_die("UC_AEMS_CAPTURE_HOOK_MISSING");
}
RtGameLayer capture_layer("Undercover AEMS capture", install_capture);
}
