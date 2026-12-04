#pragma once
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <string_view>
#include <vector>

// Single-player RX9E69 HUD package, validated before modifying any bytes.
inline constexpr std::size_t uc_hud_size = 114376;
inline constexpr uint64_t uc_hud_fingerprint = 0xb17aa6d5addbf813ULL;
inline bool uc_pc_hud_widescreen = false;

struct UcHudField { std::size_t offset; int original; int direction; int original_y; };
inline constexpr UcHudField uc_hud_fields[] = {
    {0x8ce4,-226,-1,7}, {0x8d4c,-226,-1,7}, {0x8d90,-286,-1,7}, {0x8dd4,-226,-1,7},
    {0x1103c,208,1,50}, {0x110a4,208,1,50}, {0x110e8,208,1,50}, {0x1112c,268,1,50},
    {0x14858,-194,-1,124}, {0x148ec,-194,-1,124}, {0x14984,-193,-1,124},
    {0x14a1c,-194,-1,124}, {0x14a8c,-194,-1,124}
};
inline constexpr bool uc_hud_valid_margin(int margin) { return margin==24 || margin==64; }
inline constexpr int uc_hud_down(int margin) { return margin==64 ? 32 : 0; }
inline uint32_t uc_hud_float_bits(int v) {
    const float f=static_cast<float>(v);
    uint32_t bits;
    static_assert(sizeof(f)==sizeof(bits));
    std::memcpy(&bits,&f,sizeof(bits));
    return bits;
}
inline uint32_t uc_hud_le32(const uint8_t* p) {
    return uint32_t(p[0]) | (uint32_t(p[1])<<8) | (uint32_t(p[2])<<16) | (uint32_t(p[3])<<24);
}
inline bool uc_hud_patch(std::vector<uint8_t>& bytes,int margin) {
    if (bytes.size()!=uc_hud_size || !uc_hud_valid_margin(margin)) return false;
    uint64_t hash=0xcbf29ce484222325ULL;
    for (auto v:bytes) { hash^=v; hash*=0x100000001b3ULL; }
    if (hash!=uc_hud_fingerprint) return false;
    for (const auto& field:uc_hud_fields)
        if (field.offset>bytes.size()-8 ||
            uc_hud_le32(bytes.data()+field.offset)!=uc_hud_float_bits(field.original) ||
            uc_hud_le32(bytes.data()+field.offset+4)!=uc_hud_float_bits(field.original_y))
            return false;
    for (const auto& field:uc_hud_fields) {
        const auto bits=uc_hud_float_bits(field.original+field.direction*margin);
        for (unsigned i=0;i<4;++i) bytes[field.offset+i]=static_cast<uint8_t>(bits>>(8*i));
        if (const int down=uc_hud_down(margin)) {
            const auto y=uc_hud_float_bits(field.original_y+down);
            for (unsigned i=0;i<4;++i) bytes[field.offset+4+i]=static_cast<uint8_t>(y>>(8*i));
        }
    }
    return true;
}
inline bool uc_hud_path(std::string_view path) {
    constexpr std::string_view suffix="ingamehud1p.bun";
    const auto slash=path.find_last_of("/\\");
    if(slash!=path.npos) path.remove_prefix(slash+1);
    if(path.size()!=suffix.size()) return false;
    for (std::size_t i=0;i<suffix.size();++i) {
        char c=path[i];
        if(c>='A'&&c<='Z') c=static_cast<char>(c-'A'+'a');
        if(c=='\\') c='/';
        if(c!=suffix[i]) return false;
    }
    return true;
}
inline bool uc_hud_copy(const std::vector<uint8_t>& data,uint64_t offset,
                        uint8_t* out,std::size_t count) {
    if(!out || offset>data.size() || count>data.size()-static_cast<std::size_t>(offset))
        return false;
    if(count) std::memcpy(out,data.data()+static_cast<std::size_t>(offset),count);
    return true;
}

// ResourceFile's completed buffer is still in disc byte order here.
inline bool uc_hud_ram(uint32_t addr, uint32_t size) {
    return (addr >= 0x80000000u && addr < 0x81800000u && size <= 0x81800000u-addr) ||
           (addr >= 0x90000000u && addr < 0x94000000u && size <= 0x94000000u-addr);
}
enum class UcHudResult { other, mismatch, applied };
template<class Read8, class Write8>
inline UcHudResult uc_hud_resource(uint32_t name, uint32_t data, uint32_t size,
                                   int margin, Read8 read8, Write8 write8) {
    if (!uc_hud_valid_margin(margin)) return UcHudResult::other;
    char path[260];
    std::size_t n=0;
    for (;n<sizeof(path);++n) {
        if (!uc_hud_ram(name,static_cast<uint32_t>(n+1))) return UcHudResult::other;
        path[n]=static_cast<char>(read8(name+static_cast<uint32_t>(n)));
        if (!path[n]) break;
    }
    if (n==sizeof(path) || !uc_hud_path(std::string_view(path,n))) return UcHudResult::other;
    if (size!=uc_hud_size || !uc_hud_ram(data,size)) return UcHudResult::mismatch;
    std::vector<uint8_t> bytes(size);
    for (uint32_t i=0;i<size;++i) bytes[i]=read8(data+i);
    if (!uc_hud_patch(bytes,margin)) return UcHudResult::mismatch;
    // Only the verified position fields are written, after all checks pass.
    for (const auto& field:uc_hud_fields)
        for (unsigned i=0;i<(uc_hud_down(margin)?8u:4u);++i)
            write8(data+static_cast<uint32_t>(field.offset)+i,bytes[field.offset+i]);
    return UcHudResult::applied;
}
