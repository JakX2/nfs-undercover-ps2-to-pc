#pragma once
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <cstdio>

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
// Separate opt-in: the owner supplies the replacement introduction artwork.
inline bool uc_pc_autosave_notice_enabled() {
    static const bool enabled = [] {
        const char* notice = std::getenv("UC_PC_AUTOSAVE_NOTICE");
        const char* art = std::getenv("UC_PC_AUTOSAVE_ART");
        return uc_pc_frontend_enabled() && notice && std::strcmp(notice,"1")==0 && art && *art;
    }();
    return enabled;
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
                                      Read32 read32, Read16 read16, Write16 write16) {
    if ((object & 3u) || (output & 1u) || !uc_pc_control_ram(object,104) ||
        !uc_pc_control_ram(output,2048) || read32(object+24)!=2u) return false;
    const char* label = nullptr;
    if (read32(object+100)==0x5dd496d8u &&
        uc_pc_text_equals(output,"Press the A Button to continue",read16))
        label = "Press Enter to Continue";
    else if (uc_pc_text_equals(output,"Loading. Please do not touch the Power Button or RESET.",read16))
        label = "Loading. Please do not reset or switch off your computer.";
    // These two language hashes are referenced by the original Loading.fng.
    // The top text also has a baked English version with a trailing period.
    else if (uc_pc_autosave_notice_enabled() && read32(object+100)==0x6beb01e7u)
        label = "Need for Speed Undercover uses an Autosave feature.";
    else if (uc_pc_autosave_notice_enabled() && read32(object+100)==0xef9bea80u)
        label = "When Autosave is enabled, game progress and settings are saved automatically. Do not close the game or switch off your computer while saving. Press Tab to continue.";
    if (!label) return false;
    for (uint32_t i=0;;++i) {
        const auto ch = static_cast<unsigned char>(label[i]);
        write16(output+2*i,static_cast<uint16_t>(ch));
        if (!ch) break;
    }
    return true;
}
