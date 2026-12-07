# Optional component-level SIMD; preserve scalar fallback and GX stream parsing.
function(_uc_vertex_replace old new)
    string(FIND "${_uc_gx}" "${old}" first)
    string(FIND "${_uc_gx}" "${old}" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "GX vertex SIMD anchor mismatch: ${old}")
    endif()
    string(REPLACE "${old}" "${new}" result "${_uc_gx}")
    set(_uc_gx "${result}" PARENT_SCOPE)
endfunction()
_uc_vertex_replace([=[#include "gxtex.h"]=] [=[#include "gxtex.h"
#include "gx_vertex_simd.h"]=])
_uc_vertex_replace([=[uint8_t decode_vertices(const VtxFmt& f, const uint8_t* p, uint32_t count, GVtx* out) {]=] [=[const bool uc_vertex_on=uc_vertex::enabled();
const bool uc_vertex_profile=[] { const char* s=std::getenv("UC_GX_VERTEX_PROFILE"); return s && std::strcmp(s,"1")==0; }();
std::atomic<uint64_t> uc_vertex_groups[2]{},uc_vertex_count{0};
void uc_vertex_components(const uint8_t* q,uint32_t fmt,int n,float scale,float* dst) {
    if(uc_vertex_on && uc_vertex::decode(q,fmt,unsigned(n),scale,dst)) return;
    const int stride=fmt_size(fmt);
    for(int i=0;i<n;++i) dst[i]=comp(q+i*stride,fmt,scale);
}
uint8_t decode_vertices(const VtxFmt& f, const uint8_t* p, uint32_t count, GVtx* out) {]=])
_uc_vertex_replace([=[    int nsz = fmt_size(f.nrm_fmt);]=] [=[    if(uc_vertex_profile) {
        uint64_t eligible=0,other=0;
        auto group=[&](uint32_t fmt,int n,unsigned times) {
            ((fmt<=3 && (n==2 || n==3))?eligible:other)+=times;
        };
        if(pos) group(f.pos_fmt,f.pos_n,1);
        if(nrm) group(f.nrm_fmt,3,f.nbt?3:1);
        for(int t=0;t<8;++t) if((f.hi>>(2*t))&3) group(f.tc_fmt[t],f.tc_n[t],1);
        uc_vertex_groups[0].fetch_add(eligible*count,std::memory_order_relaxed);
        uc_vertex_groups[1].fetch_add(other*count,std::memory_order_relaxed);
        uc_vertex_count.fetch_add(count,std::memory_order_relaxed);
    }
    int nsz = fmt_size(f.nrm_fmt);]=])
_uc_vertex_replace([=[            for (int i = 0; i < f.pos_n; ++i) v.pos[i] = comp(q + i * fmt_size(f.pos_fmt), f.pos_fmt, f.pos_sc);]=] [=[            uc_vertex_components(q,f.pos_fmt,f.pos_n,f.pos_sc,v.pos);]=])
_uc_vertex_replace([=[                    for (int i = 0; i < 3; ++i) dst[j][i] = comp(q + i * nsz, f.nrm_fmt, f.nrm_sc);]=] [=[                    uc_vertex_components(q,f.nrm_fmt,3,f.nrm_sc,dst[j]);]=])
_uc_vertex_replace([=[                for (int j = 0; j < n; ++j)
                    for (int i = 0; i < 3; ++i) dst[j][i] = comp(q + (j * 3 + i) * nsz, f.nrm_fmt, f.nrm_sc);]=] [=[                for (int j = 0; j < n; ++j)
                    uc_vertex_components(q+j*3*nsz,f.nrm_fmt,3,f.nrm_sc,dst[j]);]=])
_uc_vertex_replace([=[            for (int i = 0; i < f.tc_n[t]; ++i) v.tc[t][i] = comp(q + i * cs, f.tc_fmt[t], f.tc_sc[t]);]=] [=[            uc_vertex_components(q,f.tc_fmt[t],f.tc_n[t],f.tc_sc[t],v.tc[t]);]=])
_uc_vertex_replace([=[void gx_report() {]=] [=[void gx_report() {
    if(uc_vertex_on || uc_vertex_profile)
        rt_log("UC_GX_VERTEX_SIMD enabled=%d supported=%d vertices=%llu eligible_groups=%llu other_groups=%llu profile=%d",
            int(uc_vertex_on),int(uc_vertex::available()),
            (unsigned long long)uc_vertex_count.load(std::memory_order_relaxed),
            (unsigned long long)uc_vertex_groups[0].load(std::memory_order_relaxed),
            (unsigned long long)uc_vertex_groups[1].load(std::memory_order_relaxed),int(uc_vertex_profile));]=])
