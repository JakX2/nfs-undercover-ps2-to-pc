#pragma once
#include "pc_missing_string.h"

// Only exact observed frontend overlay fallbacks; never suppress valid text.
inline bool uc_song_overlay_enabled() {
    static const bool enabled = [] {
        const char* v = std::getenv("UC_PC_SONG_OVERLAY_FIX");
        return v && std::strcmp(v,"1")==0;
    }();
    return enabled;
}
inline bool uc_song_overlay_options_enabled() {
    static const bool enabled=[] {
        const char* v=std::getenv("UC_PC_SONG_OVERLAY_OPTIONS");
        return v && std::strcmp(v,"1")==0;
    }();
    return enabled;
}
inline bool uc_song_overlay_context(const UcMissingPackage& package,bool options) {
    return std::strcmp(package.data(),"FeMainMenu.fng")==0 ||
        (options && (std::strcmp(package.data(),"FEJukebox.fng")==0 ||
                     std::strcmp(package.data(),"FeMainMenu_Sub.fng")==0 ||
                     std::strcmp(package.data(),"FeEventSelect.fng")==0));
}
template<class Read32, class Read16, class MainMenu, class Write16>
inline bool uc_song_overlay_apply(uint32_t object, uint32_t output,
        Read32 read32, Read16 read16, MainMenu main_menu, Write16 write16) {
    if ((object&3u) || (output&1u) || !uc_missing_ram(object,104u) ||
        !uc_missing_ram(output,2048u) || read32(object+24u)!=2u) return false;
    const uint32_t guid=read32(object+12u), hash=read32(object+16u), language=read32(object+100u);
    if (!((guid==0x000f635bu && hash==0x545570c6u && language==0x018d53cdu) ||
          (guid==0x0010434fu && hash==0xa6d27c83u && language==0xdaeb4cddu))) return false;
    constexpr char missing[]="MISSING STRING";
    for (unsigned i=0;i<sizeof(missing);++i)
        if (read16(output+2*i)!=static_cast<uint16_t>(missing[i])) return false;
    if (!main_menu()) return false;
    write16(output,0);
    return true;
}
