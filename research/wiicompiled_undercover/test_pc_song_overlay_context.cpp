#include "pc_song_overlay.h"
#include <cassert>
#include <string>
#include <unordered_map>
int main() {
    constexpr uint32_t eng=0x81000000u,engine=0x81001000u,node=0x81002000u,name=0x81003000u;
    std::unordered_map<uint32_t,uint32_t> words{{0x8070ba10u,eng},{eng,engine},{engine+224u,node},{node+32u,1},{node+12u,name},{node+4u,0}};
    std::string text="FeMainMenu.fng";
    auto r32=[&](uint32_t a){return words.at(a);};
    auto r8=[&](uint32_t a){return uint8_t(text.c_str()[a-name]);};
    auto get=[&]{return uc_missing_package(r32,r8);};
    for (const char* n:{"FeMainMenu.fng","FeMainMenu_Sub.fng","FeEventSelect.fng","FeCarSelect.fng","Loading_Tips.fng","FESubtitler.fng","FeOptionsScreen.fng","FEJukebox.fng","FeJukebox.fng","FePauseOptionsMain.fng","Loading.fng","Autosave_Overlay.fng",""}) {
        text=n;
        auto p=get();assert(std::strcmp(p.data(),n)==0);
        assert(uc_song_overlay_context(p,false)==(text=="FeMainMenu.fng"));
        assert(uc_song_overlay_context(p,true)==(text=="FeMainMenu.fng"||text=="FEJukebox.fng"||text=="FeMainMenu_Sub.fng"||text=="FeEventSelect.fng"));
    }
    for (const std::string& n:{std::string(96,'a'),std::string("FeMainMenu.fng\n"),std::string("../x")}) {text=n;assert(get()[0]==0);}
    text="FeMainMenu.fng";
    words[node+12u]=0x817fffffu;
    assert(uc_missing_package(r32,[](uint32_t){return uint8_t('F');})[0]==0);
    words[node+12u]=name;
    words[node+32u]=0;words[node+4u]=node;assert(get()[0]==0);
    words[node+32u]=1;words[node+4u]=0;
    words[0x8070ba10u]=0;assert(get()[0]==0);
    std::puts("UC_SONG_OVERLAY_CONTEXT_TEST passed");
}
