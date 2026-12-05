// Build against the actual diagnostic-patched WiiKit GX translation unit.
// Linux synthetic test; no original game data or video backend is needed.
#include UC_GX_GENERATED
#include <cassert>
#include <cstdarg>
#include <string>
#include <sys/mman.h>
#include <vector>

uint8_t* g_mem=nullptr;
thread_local PPCContext* t_ppc=nullptr;
VideoPerf g_vperf{};
bool g_vperf_on=false;
static std::vector<std::string> logs;
void rt_log(const char* fmt, ...) {
    char buf[1024]; va_list ap; va_start(ap,fmt);
    std::vsnprintf(buf,sizeof buf,fmt,ap); va_end(ap);
    logs.emplace_back(buf);
}
void os_raise() {}
void write_png(const std::string&,int,int,const uint8_t*) {}
static bool has(const char* s) {
    for (const auto& line:logs) if(line.find(s)!=std::string::npos) return true;
    return false;
}
static void reset() {
    desync=false; stream.clear(); uc_fifo_location={}; logs.clear();
}
int main() {
    assert(!video);
    const char* flag=std::getenv("UC_GX_DESYNC_TRACE");
    const bool enabled=flag&&std::strcmp(flag,"1")==0;
    assert(uc_desync_trace==enabled);
    // CP command split across bursts, followed by invalid top-level opcode.
    const uint8_t a[]={0x08,0x50,0x11}, b[]={0x22,0x33,0x44,0x66};
    feed(a,sizeof a); assert(!desync && stream.size()==3);
    feed(b,sizeof b); assert(desync&&stream.empty()&&cp[0x50]==0x11223344u);
    assert(has("gx: unknown command 66"));
    assert(has("source=fifo op=66 dl=00000000 offset=6 remaining=1 prev_op=08 prev_offset=0 prev_len=6")==enabled);
    assert(has("vcd_lo=11223344")==enabled);
    size_t before=logs.size();feed(b,sizeof b);assert(logs.size()==before);
    reset();
    // A real display-list command with padding, BP and invalid opcode in guest RAM.
    constexpr size_t memsz=0x80002000ull;
    auto* mem=mmap(nullptr,memsz,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
    assert(mem!=MAP_FAILED);g_mem=static_cast<uint8_t*>(mem);
    const uint8_t dl[]={0,0x61,0,0,0,0,0x66};
    std::memcpy(g_mem+0x80001000u,dl,sizeof dl);
    const uint8_t call[]={0x40,0,0,0x10,0,0,0,0,sizeof dl};
    feed(call,sizeof call);assert(desync&&stream.empty());
    assert(has("source=dl op=66 dl=00001000 offset=6 remaining=1 prev_op=61 prev_offset=1 prev_len=5")==enabled);
    assert(!has("source=fifo"));
    munmap(mem,memsz);g_mem=nullptr;
    std::puts("UC_GX_DESYNC_TEST fifo_and_dl=pass");
}
