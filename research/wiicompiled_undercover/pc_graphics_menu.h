#pragma once
#include <SDL3/SDL.h>
#include <cstdio>
#include "pc_effects.h"
#include "pc_debug_customize.h"

// Use the original host quit path only after explicit confirmation.
// This is not a guest save/quit routine. Cancel is the default.
inline bool uc_pc_confirm_quit(SDL_Window* window) {
    SDL_SetWindowRelativeMouseMode(window,false);
    const SDL_MessageBoxButtonData buttons[]={
        {SDL_MESSAGEBOX_BUTTON_ESCAPEKEY_DEFAULT|SDL_MESSAGEBOX_BUTTON_RETURNKEY_DEFAULT,0,"Cancel"},
        {0,1,"Exit game"}
    };
    SDL_MessageBoxData box={SDL_MESSAGEBOX_INFORMATION,window,"Undercover - Exit game",
        "Exit Need for Speed Undercover? Unsaved progress may be lost. Do not exit while saving.",
        2,buttons,nullptr};
    int choice=-1;
    return SDL_ShowMessageBox(&box,&choice) && choice==1;
}

// Host modal dialog: runs on the render thread, just like F10.
// Never reallocates guest EFB, modifies VI aspect, or writes configuration.
inline bool uc_pc_graphics_menu(SDL_Window* window, int scale) {
    SDL_SetWindowRelativeMouseMode(window,false);
    for (;;) {
        int w=0,h=0,swap=0;
        SDL_GetWindowSize(window,&w,&h);
        const bool fullscreen=(SDL_GetWindowFlags(window)&SDL_WINDOW_FULLSCREEN)!=0;
        const bool swap_known=SDL_GL_GetSwapInterval(&swap);
        const bool blur=uc_pc_motion_blur.load(std::memory_order_relaxed);
        const bool tint=uc_pc_speedbreaker_tint.load(std::memory_order_relaxed);
        const bool debug_customize=uc_pc_debug_customize_requested.load(std::memory_order_relaxed);
        char message[768];
        std::snprintf(message,sizeof message,
            "Window: %d x %d (%s)\nInternal framebuffer: %dx (%d x %d; restart to change)\nVSync: %s\nMotion blur: %s\nSpeedbreaker tint: %s\nDebug car customization: %s (re-enter frontend to apply)\n\nF10: exit game. F11: fullscreen. Live changes are session-only.",
            w,h,fullscreen?"fullscreen":"windowed",scale,640*scale,528*scale,
            !swap_known?"unknown":swap==0?"off":swap==-1?"adaptive":"on",blur?"on":"off",tint?"on":"off",debug_customize?"requested":"original");
        const SDL_MessageBoxButtonData buttons[]={
            {SDL_MESSAGEBOX_BUTTON_ESCAPEKEY_DEFAULT|SDL_MESSAGEBOX_BUTTON_RETURNKEY_DEFAULT,0,"Resume"},
            {0,6,"Effects"},
            {0,7,"Display"},
            {0,5,"Car debug"},
            {0,4,"Exit game"}
        };
        SDL_MessageBoxData box={SDL_MESSAGEBOX_INFORMATION,window,"Undercover - PC graphics",message,5,buttons,nullptr};
        int choice=-1;
        if(!SDL_ShowMessageBox(&box,&choice)||choice<=0||choice>7) return false;
        if(choice==6) {
            const SDL_MessageBoxButtonData effects[]={
                {SDL_MESSAGEBOX_BUTTON_ESCAPEKEY_DEFAULT,0,"Back"},
                {0,1,"Motion blur"},
                {0,2,"Speedbreaker tint"}
            };
            char status[128];
            std::snprintf(status,sizeof status,"Motion blur: %s\nSpeedbreaker tint: %s\nSelect an effect to toggle it.",
                blur?"on":"off",tint?"on":"off");
            SDL_MessageBoxData fxbox={SDL_MESSAGEBOX_INFORMATION,window,"PC graphics - Effects",status,3,effects,nullptr};
            int selected=-1;
            if(SDL_ShowMessageBox(&fxbox,&selected)) {
                if(selected==1) uc_pc_motion_blur.store(!blur,std::memory_order_relaxed);
                if(selected==2) uc_pc_speedbreaker_tint.store(!tint,std::memory_order_relaxed);
            }
            continue;
        }
        if(choice==7) {
            const SDL_MessageBoxButtonData display[]={
                {SDL_MESSAGEBOX_BUTTON_ESCAPEKEY_DEFAULT,0,"Back"},
                {0,2,"Window size"},{0,3,"VSync"}
            };
            SDL_MessageBoxData displaybox={SDL_MESSAGEBOX_INFORMATION,window,"PC graphics - Display",
                "Choose a display setting.",3,display,nullptr};
            int selected=-1;
            if(!SDL_ShowMessageBox(&displaybox,&selected)||(selected!=2&&selected!=3)) continue;
            choice=selected;
        }
        if(choice==4) {
            if(uc_pc_confirm_quit(window)) return true;
            continue;
        }
        if(choice==5) {
            uc_pc_debug_customize_requested.store(!debug_customize,std::memory_order_relaxed);
            std::fprintf(stderr,"UC_PC_DEBUG_CUSTOMIZE requested=%u applies_on=frontend_rebuild\n",unsigned(!debug_customize));
            continue;
        }
        bool ok=true;
        if(choice==2) {
            const SDL_MessageBoxButtonData sizes[]={
                {SDL_MESSAGEBOX_BUTTON_ESCAPEKEY_DEFAULT,0,"Back"},
                {0,1,"854 x 480"},{0,2,"1280 x 720"},{0,3,"1600 x 900"},
                {0,4,"1920 x 1080"},{0,5,"2560 x 1440"},{0,6,"3840 x 2160"}
            };
            SDL_MessageBoxData sizebox={SDL_MESSAGEBOX_INFORMATION,window,"Window size",
                "Changes windowed output size, not internal rendering resolution.",7,sizes,nullptr};
            int selected=-1;
            if(SDL_ShowMessageBox(&sizebox,&selected)&&selected>=1&&selected<=6) {
                const int widths[]={0,854,1280,1600,1920,2560,3840}, heights[]={0,480,720,900,1080,1440,2160};
                if(fullscreen) {
                    ok=SDL_SetWindowFullscreen(window,false);
                    if(ok) ok=SDL_SyncWindow(window);
                }
                if(ok) ok=SDL_SetWindowSize(window,widths[selected],heights[selected]);
            }
        }
        if(choice==3) {
            const SDL_MessageBoxButtonData modes[]={
                {SDL_MESSAGEBOX_BUTTON_ESCAPEKEY_DEFAULT,0,"Back"},
                {0,1,"Off"},{0,2,"On"},{0,3,"Adaptive"}
            };
            SDL_MessageBoxData vsbox={SDL_MESSAGEBOX_INFORMATION,window,"VSync",
                "The original VI still paces frames.",4,modes,nullptr};
            int selected=-1;
            if(SDL_ShowMessageBox(&vsbox,&selected)&&selected>=1&&selected<=3) {
                const int intervals[]={0,0,1,-1};
                ok=SDL_GL_SetSwapInterval(intervals[selected]);
            }
        }
        if(!ok) SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_ERROR,"PC graphics",SDL_GetError(),window);
    }
}
