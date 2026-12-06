#include "pc_window_icon.h"
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <SDL3/SDL.h>
#include "rt.h"

void uc_pc_set_window_icon(SDL_Window* window) {
    auto hwnd=static_cast<HWND>(SDL_GetPointerProperty(SDL_GetWindowProperties(window),
        SDL_PROP_WINDOW_WIN32_HWND_POINTER,nullptr));
    if(!hwnd) return;
    const HINSTANCE module=GetModuleHandleW(nullptr);
    // LR_SHARED keeps the icons alive for the lifetime of the window.
    const auto set_icon=[&](WPARAM kind,int x,int y) {
        HICON icon=static_cast<HICON>(LoadImageW(module,MAKEINTRESOURCEW(101),IMAGE_ICON,
            GetSystemMetrics(x),GetSystemMetrics(y),LR_SHARED));
        if(!icon) return false;
        SendMessageW(hwnd,WM_SETICON,kind,reinterpret_cast<LPARAM>(icon));
        return true;
    };
    const bool big=set_icon(ICON_BIG,SM_CXICON,SM_CYICON);
    const bool small=set_icon(ICON_SMALL,SM_CXSMICON,SM_CYSMICON);
    rt_log("UC_PC_ICON big=%d small=%d",int(big),int(small));
}
