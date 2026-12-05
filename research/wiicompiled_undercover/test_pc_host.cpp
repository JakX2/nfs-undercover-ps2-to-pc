#include "pc_settings.h"
#include "pc_gamepad.h"
#include <cassert>
#include <sstream>
#include <iostream>
int main() {
    std::istringstream input("# test\r\nscale = 2\r\nwindow=1920x1080\nfullscreen=on\naspect=16:9\nframes_ahead=3\ninput=pad\nvsync=adaptive\ngamepad=pc\nwii_home_menu=on\nskip_wii_warnings=on\nmotion_blur=off\n");
    auto c=uc_read_settings(input);
    assert(c.scale==2 && c.width==1920 && c.height==1080 && c.fullscreen==1 && c.aspect==1 && c.frames_ahead==3 && c.input==1 && c.vsync==-1 && c.racing_pad && c.wii_home_menu && c.skip_wii_warnings && !c.motion_blur);
    for(auto invalid:{"scale=5","scale=2x","scale=-1","window=1920x","window=0x900","window=900x900junk","fullscreen=true","aspect=21:9","frames_ahead=0","input=mouse","vsync=2","gamepad=unknown","wii_home_menu=yes","skip_wii_warnings=yes","motion_blur=yes","scale=1\nscale=2","bad=1","scale=","scale"}) {
        std::istringstream bad(invalid); bool rejected=false;
        try { (void)uc_read_settings(bad); } catch(const std::runtime_error&) { rejected=true; }
        assert(rejected);
    }
    std::istringstream empty(""); c=uc_read_settings(empty);
    assert(c.scale==-1 && c.aspect==-1 && c.fullscreen==-1 && c.input==-1 && !c.racing_pad && !c.wii_home_menu && !c.skip_wii_warnings && c.vsync==0 && c.motion_blur);
    assert(!c.porsche_livery_ps2);
    for (const auto* v : {"wii","ps2"}) {
        std::istringstream livery(std::string("porsche_livery=")+v+"\n");
        assert(uc_read_settings(livery).porsche_livery_ps2==(std::string(v)=="ps2"));
    }
    for (const auto* v : {"PS2","black","","ps2\nporsche_livery=wii"}) {
        std::istringstream bad(std::string("porsche_livery=")+v);
        bool rejected=false;
        try { (void)uc_read_settings(bad); } catch(const std::runtime_error&) { rejected=true; }
        assert(rejected);
    }
    std::istringstream warning_off("skip_wii_warnings=off\n");
    assert(!uc_read_settings(warning_off).skip_wii_warnings);
    std::istringstream home_off("wii_home_menu=off\n");
    assert(!uc_read_settings(home_off).wii_home_menu);
    for(unsigned b=0;b<64;++b) for(float lt:{-1.f,0.f,.15f,.2f,1.f,2.f}) for(float rt:{-1.f,0.f,.15f,.2f,1.f,2.f}) {
        auto p=uc_racing_pad(b&1,b&2,b&4,b&8,b&16,b&32,lt,rt);
        unsigned expect=0; const unsigned bits[]={0x10,0x40,0x20,8,0x80,4};
        for(int i=0;i<6;++i) if(b&(1<<i)) expect|=bits[i];
        if(lt>.15f) expect|=0x2000; if(rt>.15f) expect|=0x200;
        assert(p.buttons==expect && p.lt==std::clamp(lt,0.f,1.f) && p.rt==std::clamp(rt,0.f,1.f));
    }
    std::cout<<"UC_PC_HOST_TEST config validation and 2304 controller cases passed\n";
}
