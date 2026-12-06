# Read-only trace; no guest timing, interrupt, selection or queue policy changes.
_uc_vi_replace([=[#include "pc_vi_ready.h"]=] [=[#include "pc_vi_ready.h"
#include "pc_vi_trace.h"]=])
_uc_vi_replace([=[uc_vi::State uc_vi_state;]=] [=[uc_vi::State uc_vi_state;
uc_vi_trace::Recorder uc_vi_trace_rec;
FILE* uc_vi_trace_file=nullptr;
uint32_t uc_vi_trace_consumed=0;
void uc_vi_trace_open() {
    const char* path=std::getenv("UC_VI_TRACE_FILE");
    if(!path || !*path)return;
    uc_vi_trace_file=std::fopen(path,"wb");
    if(!uc_vi_trace_file){rt_log("UC_VI_TRACE open failed: %s",path);return;}
    if(std::fprintf(uc_vi_trace_file,"seq,ns,event,retrace,address,other,generation,latest,link,ok\n")<0 || std::fflush(uc_vi_trace_file)!=0) {
        std::fclose(uc_vi_trace_file);uc_vi_trace_file=nullptr;rt_log("UC_VI_TRACE header failed");return;
    }
    uc_vi_trace_rec.start();rt_log("UC_VI_TRACE enabled path=%s",path);
}
void uc_vi_trace_flush(bool close=false) {
    if(!uc_vi_trace_file)return;
    if(close)uc_vi_trace_rec.stop();
    uint64_t lost=0;
    const bool ok=uc_vi_trace_rec.drain(uc_vi_trace_file,lost);
    if(lost)rt_log("UC_VI_TRACE dropped=%llu",(unsigned long long)lost);
    if(!ok){rt_log("UC_VI_TRACE write failed");uc_vi_trace_rec.stop();}
    if(close || !ok){std::fclose(uc_vi_trace_file);uc_vi_trace_file=nullptr;}
}]=])
_uc_vi_replace([=[        t.uc_generation=cnt.frames; // also used by optional SMAA intermediate cache]=] [=[        t.uc_generation=cnt.frames; // also used by optional SMAA intermediate cache
        if(uc_vi_trace_rec.active())uc_vi_trace_rec.copy(retraces.load(),dest,t.uc_generation);]=])
_uc_vi_replace([=[    const uint32_t uc_requested=xfb_addr.load();]=] [=[    const auto uc_choice=uc_vi_trace_rec.select(xfb_addr,retraces,uc_vi_trace_consumed,cnt.frames);
    const uint32_t uc_requested=uc_choice.address;
    uint32_t uc_trace_selected=0;]=])
_uc_vi_replace([=[        if((g_vperf_on || uc_vi_ready_first) && t.name && t.w>0 && t.h>0 && dw>0 && dh>0) {
            uc_present_generation=t.uc_generation;]=] [=[        if((g_vperf_on || uc_vi_ready_first || uc_vi_trace_rec.active()) && t.name && t.w>0 && t.h>0 && dw>0 && dh>0) {
            uc_present_generation=t.uc_generation;
            uc_trace_selected=it->first;]=])
_uc_vi_replace([=[    const bool uc_swap_ok=SDL_GL_SwapWindow(win);]=] [=[    const bool uc_swap_ok=SDL_GL_SwapWindow(win);
    if(uc_vi_trace_rec.active())uc_vi_trace_rec.swap(retraces.load(),uc_trace_selected,uc_present_generation,cnt.frames,uc_choice.seq,uc_swap_ok);]=])
_uc_vi_replace([=[void video_set_xfb(uint32_t a) { xfb_addr.store(a); }]=] [=[void video_set_xfb(uint32_t a) { uc_vi_trace_rec.request(xfb_addr,retraces,a); }]=])
_uc_vi_replace([=[    retraces.fetch_add(1);]=] [=[    uc_vi_trace_rec.retrace(retraces,xfb_addr);]=])
_uc_vi_replace([=[    warm_start();

    auto t0 = Clock::now(), t_title = t0;]=] [=[    uc_vi_trace_open();
    warm_start();

    auto t0 = Clock::now(), t_title = t0;]=])
_uc_vi_replace([=[            frames_then = cnt.frames;]=] [=[            uc_vi_trace_flush();
            frames_then = cnt.frames;]=])
_uc_vi_replace([=[            std::fflush(stdout);
            std::_Exit(0);]=] [=[            uc_vi_trace_flush(true);
            std::fflush(stdout);
            std::_Exit(0);]=])
_uc_vi_replace([=[            auto tp = Clock::now();
            present();]=] [=[            auto tp = Clock::now();
            if(uc_vi_trace_rec.active())uc_vi_trace_consumed=r;
            present();]=])
