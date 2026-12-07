#pragma once
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <cstdio>
#include "pc_input_device.h"
#include "pc_profile_frontend.h"

// RX9E69 controls screen: override only the two menu-action labels
// whose object AND localization hashes were verified in the owner ELF.
// All normal string lookup, caching and glyph rendering stay in place.
inline const char* uc_pc_control_label(uint32_t object, uint32_t language) {
    if (object == 0xef3ef121u && language == 0xd8af6485u) return "Accept";
    if (object == 0xef3ef122u && language == 0xc1c92f0fu) return "Back";
    return nullptr;
}
inline bool uc_pc_control_ram(uint32_t addr, uint32_t size) {
    return (addr >= 0x80000000u && addr < 0x81800000u && size <= 0x81800000u-addr) ||
           (addr >= 0x90000000u && addr < 0x94000000u && size <= 0x94000000u-addr);
}
template<class Read32, class Write16>
inline bool uc_pc_control_text_apply(uint32_t object, uint32_t output,
                                     Read32 read32, Write16 write16) {
    if ((object & 3u) || (output & 1u) ||
        !uc_pc_control_ram(object, 104) || !uc_pc_control_ram(output, 2048))
        return false;
    // FEString type = 2, object hash +16, language hash +100.
    if (read32(object+24) != 2u || !read32(0x8070ba9cu)) return false;
    const char* label = uc_pc_control_label(read32(object+16), read32(object+100));
    if (!label) return false;
    // RenderString supplies a 1024-code-unit temporary guest buffer.
    // Write only the replacement plus its terminator; no object mutation.
    for (uint32_t i=0;;++i) {
        const auto ch = static_cast<unsigned char>(label[i]);
        write16(output+2*i, static_cast<uint16_t>(ch));
        if (!ch) break;
    }
    return true;
}
inline bool uc_pc_control_text_enabled() {
    static const bool enabled = [] {
        const char* text = std::getenv("UC_PC_CONTROL_TEXT");
        const char* classic = std::getenv("UC_CLASSIC_CONTROLLER");
        const char* art = std::getenv("UC_PC_CONTROL_ART");
        return text && std::strcmp(text,"1")==0 && classic &&
            std::strcmp(classic,"1")==0 && art && *art;
    }();
    return enabled;
}

// Only exact rendered English messages are replaced; do not touch the
// shared language table or any loading/saving state.
inline bool uc_pc_frontend_enabled() {
    static const bool enabled = [] {
        const char* pc = std::getenv("UC_PC_FRONTEND");
        const char* classic = std::getenv("UC_CLASSIC_CONTROLLER");
        return pc && std::strcmp(pc,"1")==0 && classic && std::strcmp(classic,"1")==0;
    }();
    return enabled;
}
// Separate opt-in: presentation only; no replacement art required.
inline bool uc_pc_autosave_notice_enabled() {
    static const bool enabled = [] {
        const char* notice = std::getenv("UC_PC_AUTOSAVE_NOTICE");
        return uc_pc_frontend_enabled() && notice && std::strcmp(notice,"1")==0;
    }();
    return enabled;
}
// Read-only bounded equivalent of cFEng::FindPackageWithControl for RX9E69.
template<class Read32, class Read8>
inline bool uc_pc_package_in_control(Read32 read32, Read8 read8, const char* expected) {
    auto valid = [](uint32_t a, uint32_t n) {
        return !(a & 3u) && uc_pc_control_ram(a,n);
    };
    const uint32_t eng = read32(0x8070ba10u);
    if (!valid(eng,4)) return false;
    const uint32_t engine = read32(eng);
    if (!valid(engine,228)) return false;
    uint32_t node = read32(engine+224u);
    for (unsigned i=0; node && i<128; ++i) {
        if (!valid(node,36)) return false;
        if (read32(node+32u)) {
            const uint32_t name = read32(node+12u);
            const auto length = static_cast<uint32_t>(std::strlen(expected)+1);
            if (!uc_pc_control_ram(name,length)) return false;
            for (unsigned j=0;j<length;++j)
                if (read8(name+j)!=static_cast<uint8_t>(expected[j])) return false;
            return true;
        }
        node = read32(node+4u);
    }
    return false;
}
template<class Read32, class Read8>
inline bool uc_pc_loading_in_control(Read32 read32, Read8 read8) {
    return uc_pc_package_in_control(read32,read8,"Loading.fng");
}
// GUID at +12 verified by FEFindByGUID, hash at +16 and type at +24.
// Only the unused ZL label and its three line pieces in each variant.
template<class Read32>
inline bool uc_pc_unused_control_candidate(uint32_t obj, Read32 read32) {
    if ((obj&3u) || !uc_pc_control_ram(obj,28u)) return false;
    const auto type=read32(obj+24u), hash=read32(obj+16u), guid=read32(obj+12u);
    if (type==2u) return hash==0xd71d18c6u && guid==0x176e9au;
    if (type!=1u) return false;
    switch (guid) {
        case 0x176e5bu: case 0x1775ceu: case 0x177560u: case 0x1774f2u: case 0x177483u:
            return hash==0x56581e34u;
        case 0x176e5cu: case 0x1775cfu: case 0x177561u: case 0x1774f3u: case 0x177484u:
            return hash==0x254a74f5u;
        case 0x176e5du: case 0x1775d0u: case 0x177562u: case 0x1774f4u: case 0x177485u:
            return hash==0xfeccb20bu;
        default: return false;
    }
}
inline bool uc_pc_intro_text_candidate(uint32_t object, uint32_t language) {
    return object==0x94af4029u && (language==0x6beb01e7u || language==0xef9bea80u);
}
template<class Read32>
inline bool uc_pc_intro_image_candidate(uint32_t object, Read32 read32) {
    if ((object&3u) || !uc_pc_control_ram(object,28) || read32(object+24u)!=1u)
        return false;
    const uint32_t hash=read32(object+16u);
    return hash==0x473b65e5u || hash==0x072ae3c9u;
}
template<class Read16>
inline bool uc_pc_text_equals(uint32_t output, const char* text, Read16 read16) {
    for (uint32_t i=0; i<1024; ++i) {
        const auto ch = static_cast<unsigned char>(text[i]);
        if (read16(output+2*i) != ch) return false;
        if (!ch) return true;
    }
    return false;
}
template<class Read32, class Read16, class Write16>
inline bool uc_pc_frontend_text_apply(uint32_t object, uint32_t output,
                                      Read32 read32, Read16 read16, Write16 write16,
                                      bool loading_active = false) {
    if ((object & 3u) || (output & 1u) || !uc_pc_control_ram(object,104) ||
        !uc_pc_control_ram(output,2048) || read32(object+24)!=2u) return false;
    const char* label = nullptr;
    const char* custom=std::getenv("UC_PC_CUSTOM_KEYS");
    const char* title=uc_pc_title_prompt(std::getenv("UC_PC_CONTROL_DEVICE"),custom && std::strcmp(custom,"1")==0);
    if (title && read32(object+100)==0x5dd496d8u &&
        uc_pc_text_equals(output,"Press the A Button to continue",read16))
        label = title;
    else if (uc_pc_text_equals(output,"Loading. Please do not touch the Power Button or RESET.",read16))
        label = "Loading. Please do not reset or switch off your computer.";
    else if (loading_active && uc_pc_autosave_notice_enabled() &&
             uc_pc_intro_text_candidate(read32(object+16),read32(object+100))) {
        const auto language = read32(object+100);
        if (language==0x6beb01e7u)
            label = "Need for Speed Undercover uses an Autosave feature.";
        else if (language==0xef9bea80u)
            label = "When Autosave is enabled, game progress and settings are saved automatically. Do not close the game or switch off your computer while saving.";
    }
    if (!label) return false;
    for (uint32_t i=0;;++i) {
        const auto ch = static_cast<unsigned char>(label[i]);
        write16(output+2*i,static_cast<uint16_t>(ch));
        if (!ch) break;
    }
    return true;
}
