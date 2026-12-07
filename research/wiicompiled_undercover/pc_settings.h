#pragma once
#include <charconv>
#include <cstdlib>
#include <fstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <system_error>
#include <unordered_set>
#include "pc_anisotropy.h"
#include "pc_fxaa.h"
#include "pc_texture_filtering.h"
#include "pc_input_device.h"

// Host settings only. No guest-memory edits or implicit writes to saves.
struct UcPcSettings {
    int scale = -1, width = 0, height = 0, fullscreen = -1;
    int aspect = -1, frames_ahead = 0, input = -1;
    int vsync = 0; // original default: VI paces presentation
    int brightness = 100; // host midtone gamma, 100 preserves original
    int anisotropy = 1; // original sampler behavior; restart to change
    bool trilinear = false; // optional mip-level interpolation
    bool fxaa = false, smaa = false; // mutually exclusive final display filters, restart required
    int hud_margin = 0; // original, wide (24), edge (64 outward, 32 down)
    bool porsche_livery_ps2 = false; // startup only, shared platform artwork
    bool vehicle_detail_high = false; // startup only, original by default
    double scenery_distance = 1.0, traffic_spawn_distance = 1.0; // restart required
    bool keyboard_wasd = false; // launcher chooses matching explicit --keys file
    bool motion_blur = true;
    bool speedbreaker_tint = true;
    UcControlDevice control_device = UcControlDevice::legacy;
    bool racing_pad = false;
    bool skip_wii_warnings = false; // optional early strap-screen skip
    bool wii_home_menu = false; // PC host: no console system menu by default
};
inline UcPcSettings uc_pc_settings;
inline std::string_view uc_trim(std::string_view s) {
    auto a = s.find_first_not_of(" \t\r"), b = s.find_last_not_of(" \t\r");
    return a == s.npos ? std::string_view{} : s.substr(a,b-a+1);
}
inline int uc_int(std::string_view s, int low, int high) {
    int v = 0;
    auto r = std::from_chars(s.data(),s.data()+s.size(),v);
    if (r.ec != std::errc{} || r.ptr != s.data()+s.size() || v<low || v>high)
        throw std::runtime_error("invalid numeric value");
    return v;
}
// Exact tokens avoid locale-dependent float parsing and arbitrary multipliers.
inline double uc_distance_factor(std::string_view v, bool traffic) {
    if(v=="1") return 1.0;
    if(v=="1.5") return 1.5;
    if(v=="2") return 2.0;
    if(traffic && v=="1.25") return 1.25;
    // Migrate previously supported experimental values to the new ceiling.
    if(v=="2.5" || v=="3") return 2.0;
    return 0.0;
}
inline double uc_distance_setting(std::string_view v, bool traffic) {
    const double factor=uc_distance_factor(v,traffic);
    if(factor==0.0) throw std::runtime_error(traffic ?
        "expected 1, 1.25, 1.5 or 2" : "expected 1, 1.5 or 2");
    return factor;
}
// Explicit legacy research override for direct executable launches.
// Invalid overrides retain the old fail-closed original behavior.
inline double uc_distance_override(const char* key, double configured, bool traffic) {
    const char* mode=std::getenv(key);
    if(!mode) return configured;
    const double factor=uc_distance_factor(mode,traffic);
    return factor==0.0 ? 1.0 : factor;
}
inline UcPcSettings uc_read_settings(std::istream& in) {
    UcPcSettings c;
    std::unordered_set<std::string> seen;
    std::string line;
    unsigned n = 0;
    while (std::getline(in,line)) {
        ++n;
        if (n>128 || line.size()>1024) throw std::runtime_error("settings file too large");
        auto s = uc_trim(line);
        if (s.empty() || s.front()=='#' || s.front()==';') continue;
        try {
            auto eq=s.find('=');
            if(eq==s.npos) throw std::runtime_error("expected key=value");
            auto k=uc_trim(s.substr(0,eq)), v=uc_trim(s.substr(eq+1));
            if (v.empty() || !seen.emplace(k).second) throw std::runtime_error("empty or duplicate setting");
            if(k=="scale") c.scale=v=="auto"?0:uc_int(v,1,4);
            else if(k=="brightness") c.brightness=uc_int(v,70,150);
            else if(k=="anisotropy") c.anisotropy=uc_af::parse(v);
            else if(k=="texture_filtering") c.trilinear=uc_tf::parse(v);
            else if(k=="antialiasing") {
                c.smaa=v=="smaa"; c.fxaa=!c.smaa && uc_fxaa::parse(v);
            }
            else if(k=="window") {
                auto x=v.find('x');
                if(x==v.npos) throw std::runtime_error("expected WIDTHxHEIGHT");
                c.width=uc_int(v.substr(0,x),64,7680); c.height=uc_int(v.substr(x+1),48,4320);
            } else if(k=="fullscreen") {
                if(v=="on") c.fullscreen=1; else if(v=="off") c.fullscreen=0;
                else throw std::runtime_error("expected on or off");
            } else if(k=="aspect") {
                if(v=="16:9") c.aspect=1; else if(v=="4:3") c.aspect=0;
                else if(v=="console") c.aspect=-1; else throw std::runtime_error("expected console, 16:9 or 4:3");
            } else if(k=="frames_ahead") c.frames_ahead=uc_int(v,1,4);
            else if(k=="input") {
                if(v=="auto") c.input=0; else if(v=="pad") c.input=1; else if(v=="keyboard") c.input=2;
                else if(v=="keys") c.input=-1; else throw std::runtime_error("expected keys, auto, pad or keyboard");
            } else if(k=="vsync") {
                if(v=="off") c.vsync=0; else if(v=="on") c.vsync=1; else if(v=="adaptive") c.vsync=-1;
                else throw std::runtime_error("expected off, on or adaptive");
            } else if(k=="hud_position") {
                if(v=="original") c.hud_margin=0; else if(v=="wide") c.hud_margin=24;
                else if(v=="edge") c.hud_margin=64; else throw std::runtime_error("expected original, wide or edge");
            } else if(k=="vehicle_detail") {
                if(v=="default") c.vehicle_detail_high=false; else if(v=="high") c.vehicle_detail_high=true;
                else throw std::runtime_error("expected default or high");
            } else if(k=="scenery_distance") {
                c.scenery_distance=uc_distance_setting(v,false);
            } else if(k=="traffic_spawn_distance") {
                c.traffic_spawn_distance=uc_distance_setting(v,true);
            } else if(k=="porsche_livery") {
                if(v=="wii") c.porsche_livery_ps2=false; else if(v=="ps2") c.porsche_livery_ps2=true;
                else throw std::runtime_error("expected wii or ps2");
            } else if(k=="keyboard_preset") {
                if(v=="arrows") c.keyboard_wasd=false; else if(v=="wasd") c.keyboard_wasd=true;
                else if(v=="custom") c.keyboard_wasd=false; // actual profile supplied by --keys
                else throw std::runtime_error("expected arrows, wasd or custom");
            } else if(k=="speedbreaker_tint") {
                if(v=="on") c.speedbreaker_tint=true; else if(v=="off") c.speedbreaker_tint=false;
                else throw std::runtime_error("expected on or off");
            } else if(k=="motion_blur") {
                if(v=="on") c.motion_blur=true; else if(v=="off") c.motion_blur=false;
                else throw std::runtime_error("expected on or off");
            } else if(k=="skip_wii_warnings") {
                if(v=="on") c.skip_wii_warnings=true; else if(v=="off") c.skip_wii_warnings=false;
                else throw std::runtime_error("expected on or off");
            } else if(k=="wii_home_menu") {
                if(v=="on") c.wii_home_menu=true; else if(v=="off") c.wii_home_menu=false;
                else throw std::runtime_error("expected on or off");
            } else if(k=="control_device") {
                c.control_device=uc_parse_control_device(v);
            } else if(k=="gamepad") {
                if(v=="classic") c.racing_pad=false; else if(v=="pc") c.racing_pad=true;
                else throw std::runtime_error("expected classic or pc");
            } else throw std::runtime_error("unknown setting");
        } catch(const std::exception& e) {
            throw std::runtime_error("line "+std::to_string(n)+": "+e.what());
        }
    }
    if(in.bad() || (!in.eof() && in.fail())) throw std::runtime_error("settings read failed");
    // Explicit device selection wins over old input/gamepad settings in any order.
    if(c.control_device!=UcControlDevice::legacy) {
        c.racing_pad=uc_pc_racing_device(c.control_device);
        c.input=c.control_device==UcControlDevice::keyboard?2:1;
    }
    return c;
}
inline UcPcSettings uc_load_settings(const char* path) {
    std::ifstream in(path);
    if(!in) throw std::runtime_error("cannot open settings file");
    return uc_read_settings(in);
}
