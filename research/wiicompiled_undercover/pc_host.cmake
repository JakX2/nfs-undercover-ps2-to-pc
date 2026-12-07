# This include runs inside the pinned renderer source generation pipeline.
option(UC_PC_HOST "Build optional PC configuration and racing gamepad" OFF)
if(UC_PC_HOST)
    function(_uc_pc_replace var old new)
        string(FIND "${${var}}" "${old}" pos)
        if(pos LESS 0)
            message(FATAL_ERROR "PC host patch anchor missing: ${old}")
        endif()
        string(REPLACE "${old}" "${new}" result "${${var}}")
        set(${var} "${result}" PARENT_SCOPE)
    endfunction()
    _uc_pc_replace(_uc_video [=[#include "video.h"]=] [=[#include "video.h"
#include "pc_settings.h"
#include "pc_gamepad.h"
#include "pc_graphics_menu.h"]=])
    _uc_pc_replace(_uc_video [=[    stick(g, SDL_GAMEPAD_AXIS_LEFTX, SDL_GAMEPAD_AXIS_LEFTY, s.lx, s.ly);]=] [=[    if (uc_pc_settings.racing_pad) {
        auto down = [&](SDL_GamepadButton b) { return SDL_GetGamepadButton(g,b); };
        auto p = uc_racing_pad(down(SDL_GAMEPAD_BUTTON_SOUTH),down(SDL_GAMEPAD_BUTTON_EAST),
            down(SDL_GAMEPAD_BUTTON_WEST),down(SDL_GAMEPAD_BUTTON_NORTH),
            down(SDL_GAMEPAD_BUTTON_LEFT_SHOULDER),down(SDL_GAMEPAD_BUTTON_RIGHT_SHOULDER),
            axis(g,SDL_GAMEPAD_AXIS_LEFT_TRIGGER),axis(g,SDL_GAMEPAD_AXIS_RIGHT_TRIGGER));
        s.buttons = (s.buttons & ~(CL_A|CL_B|CL_X|CL_Y|CL_L|CL_R|CL_ZL|CL_ZR)) | p.buttons;
        s.lt=p.lt; s.rt=p.rt;
    }
    stick(g, SDL_GAMEPAD_AXIS_LEFTX, SDL_GAMEPAD_AXIS_LEFTY, s.lx, s.ly);]=])
    if(UC_PC_MW_PRESET)
        _uc_pc_replace(_uc_video [=[#include "pc_gamepad.h"]=] [=[#include "pc_gamepad.h"
#include "pc_mw_live.h"]=])
        _uc_pc_replace(_uc_video [=[    return chan >= 0 && chan < 4 ? classic[chan] : ClassicState{};]=] [=[    if (chan < 0 || chan >= 4) return {};
    auto state=classic[chan];
    if (uc_pc_racing_device(uc_pc_settings.control_device) && uc_pc_settings.racing_pad && uc_mw_pilot_enabled()) {
        static UcMwGate gates[4];
        if (!state.connected) gates[chan]=UcMwGate{};
        else {
            const auto mapped=gates[chan].map(state.buttons,state.lt,state.rt,uc_mw_epoch.load(std::memory_order_acquire));
            state.buttons=mapped.buttons; state.lt=mapped.lt; state.rt=mapped.rt;
        }
    }
    return state;]=])
    endif()
    _uc_pc_replace(_uc_video [=[    SDL_GL_SetSwapInterval(0);                   // VI paces the presents]=] [=[    int swap = uc_pc_settings.vsync;
    if (!SDL_GL_SetSwapInterval(swap) && swap != 0) {
        rt_log("UC_PC_HOST requested swap interval unavailable: %s; using original mode", SDL_GetError());
        SDL_GL_SetSwapInterval(0);
    }
    int actual_swap=0;
    if (SDL_GL_GetSwapInterval(&actual_swap)) rt_log("UC_PC_HOST swap_interval=%d racing_pad=%d",actual_swap,int(uc_pc_settings.racing_pad));]=])
    # Filter after all keyboard, script and gamepad sources have merged.
    _uc_pc_replace(_uc_video [=[    update_rumble();
    std::lock_guard<std::mutex> lk(pad_mx);]=] [=[    if (!uc_pc_settings.wii_home_menu) {
        p.buttons &= ~0x8000u; // Remote HOME
        for (auto& state : c) state.buttons &= ~CL_HOME;
    }
    update_rumble();
    std::lock_guard<std::mutex> lk(pad_mx);]=])
    # If the keyboard profile assigns Escape to guest pause, do not consume
    # it in the blocking host dialog. F10 is the PC host-dialog shortcut.
    _uc_pc_replace(_uc_video [=[            if (e.type == SDL_EVENT_KEY_DOWN && e.key.scancode == SDL_SCANCODE_ESCAPE && !e.key.repeat) {]=] [=[            const char* classic_mode = std::getenv("UC_CLASSIC_CONTROLLER");
            const bool guest_escape = classic_mode && std::strcmp(classic_mode, "1") == 0 &&
                input_mode() != INPUT_MODE_PAD &&
                std::any_of(bindings.begin(), bindings.end(), [](const Binding& b) {
                    return b.classic && !b.mouse && b.key == SDL_SCANCODE_ESCAPE && b.bits == CL_PLUS;
                });
            if (e.type == SDL_EVENT_KEY_DOWN && !e.key.repeat &&
                (e.key.scancode == SDL_SCANCODE_F10 ||
                 (e.key.scancode == SDL_SCANCODE_ESCAPE && !guest_escape))) {]=])
    # Reuse a single explicit exit confirmation for F10 and F1.
    _uc_pc_replace(_uc_video [=[                const SDL_MessageBoxButtonData buttons[] = {
                    {SDL_MESSAGEBOX_BUTTON_ESCAPEKEY_DEFAULT | SDL_MESSAGEBOX_BUTTON_RETURNKEY_DEFAULT, 0, "Resume"},
                    {0, 1, "Quit"}};
                SDL_MessageBoxData box = {SDL_MESSAGEBOX_INFORMATION, win, base_title.c_str(), "Paused.",
                                          2, buttons, nullptr};
                int choice = 0;
                SDL_SetWindowRelativeMouseMode(win, false);
                if (SDL_ShowMessageBox(&box, &choice) && choice == 1) quit = true;]=] [=[                if (uc_pc_confirm_quit(win)) { quit = true; break; }]=])
    # F1 opens live settings; F10 opens exit confirmation.
    _uc_pc_replace(_uc_video [=[            // F12: the next frame's GX commands to a file (debugging, as WIIKIT_GXTRACE)]=] [=[            if (e.type == SDL_EVENT_KEY_DOWN && e.key.scancode == SDL_SCANCODE_F1 && !e.key.repeat) {
                if (uc_pc_graphics_menu(win, S)) { quit = true; break; }
                continue;
            }
            // F12: the next frame's GX commands to a file (debugging, as WIIKIT_GXTRACE)]=])
    set(_uc_boot_original "${WIIKIT_RUNTIME}/wiiboot.cpp")
    file(SHA256 "${_uc_boot_original}" _uc_boot_sha)
    if(NOT _uc_boot_sha STREQUAL "7876b88d4c11d268bd8f9c8512c2cc6a703563745cba4b3ff3045c630e61804a")
        message(FATAL_ERROR "Unexpected WiiKit wiiboot.cpp identity")
    endif()
    file(READ "${_uc_boot_original}" _uc_boot)
    _uc_pc_replace(_uc_boot [=[#include "video.h"]=] [=[#include "video.h"
#include "pc_settings.h"
#include "pc_effects.h"
#include "pc_hud_layout.h"]=])
    _uc_pc_replace(_uc_boot [=[    for (int i = 2; i < argc; ++i) {]=] [=[    int first=2;
    if (argc>2 && !std::strcmp(argv[2],"--config")) {
        if(argc<4) { std::fprintf(stderr,"wiiboot: --config needs a path\n"); return 2; }
        try { uc_pc_settings=uc_load_settings(argv[3]); }
        catch(const std::exception& e) { std::fprintf(stderr,"wiiboot: config: %s\n",e.what()); return 2; }
        const auto& c=uc_pc_settings;
        std::fprintf(stderr,"UC_PC_INPUT device=%s input=%d racing_pad=%d\n",uc_control_device_name(c.control_device),c.input,int(c.racing_pad));
        std::fprintf(stderr,"UC_PC_DISTANCE_CONFIG scenery=%.2f traffic=%.2f\n",c.scenery_distance,c.traffic_spawn_distance);
        uc_pc_motion_blur.store(c.motion_blur,std::memory_order_relaxed);
        uc_pc_speedbreaker_tint.store(c.speedbreaker_tint,std::memory_order_relaxed);
        if(c.scale>=0) vo.scale=c.scale;
        if(c.width) { vo.window_w=c.width; vo.window_h=c.height; }
        if(c.fullscreen>=0) vo.fullscreen=c.fullscreen!=0;
        if(c.aspect>=0) so.aspect=c.aspect;
        if(c.frames_ahead) vo.frames_ahead=c.frames_ahead;
        if(c.input>=0) vo.input=c.input;
        first=4;
    }
    for (int i = first; i < argc; ++i) {]=])
    _uc_pc_replace(_uc_boot [=[        } else if (!std::strcmp(argv[i], "--fullscreen")) vo.fullscreen = true;]=] [=[        } else if (!std::strcmp(argv[i], "--fullscreen")) vo.fullscreen = true;
        else if (!std::strcmp(argv[i], "--windowed")) vo.fullscreen = false;]=])
    _uc_pc_replace(_uc_boot [=[    if (!gamecube) vo.widescreen = sysconf_prepare(nand.c_str(), so);]=] [=[    if (!gamecube) vo.widescreen = sysconf_prepare(nand.c_str(), so);
    uc_pc_hud_widescreen = !gamecube && vo.widescreen;
    rt_log("UC_HUD_LAYOUT boot margin=%d widescreen=%d", uc_pc_settings.hud_margin, int(uc_pc_hud_widescreen));]=])
    set(_uc_boot_generated "${CMAKE_CURRENT_BINARY_DIR}/uc_pc_wiiboot.cpp")
    file(CONFIGURE OUTPUT "${_uc_boot_generated}" CONTENT "${_uc_boot}" @ONLY)
    get_target_property(_uc_boot_sources wiiboot SOURCES)
    if(NOT _uc_boot_original IN_LIST _uc_boot_sources)
        message(FATAL_ERROR "Unexpected WiiKit boot source layout")
    endif()
    list(REMOVE_ITEM _uc_boot_sources "${_uc_boot_original}")
    set_property(TARGET wiiboot PROPERTY SOURCES "${_uc_boot_sources}")
    target_sources(wiiboot PRIVATE "${_uc_boot_generated}")
    target_include_directories(wiiboot PRIVATE "${CMAKE_CURRENT_LIST_DIR}")
    include("${CMAKE_CURRENT_LIST_DIR}/pc_startup.cmake")
    message(STATUS "UC_PC_HOST enabled: --config FILE must immediately follow disc path")
endif()
