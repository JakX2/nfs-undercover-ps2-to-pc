#pragma once
#include <cstdint>
#include <cstring>
#include <cstdlib>
#if defined(__x86_64__) || defined(_M_X64)
#include <emmintrin.h>
#define UC_VERTEX_SSE2 1
#else
#define UC_VERTEX_SSE2 0
#endif
namespace uc_vertex {
inline bool available() { return UC_VERTEX_SSE2 != 0; }
inline bool enabled() {
    static const bool on=[] { const char* s=std::getenv("UC_GX_VERTEX_SIMD"); return available() && s && std::strcmp(s,"1")==0; }();
    return on;
}
// Only 2/3 integer components, exact input/output widths. Caller retains
// the existing scalar decoder for all other cases, including guest floats.
inline bool decode(const uint8_t* q,unsigned fmt,unsigned n,float scale,float* out) {
#if UC_VERTEX_SSE2
    if((n!=2 && n!=3) || fmt>3) return false;
    __m128i x;
    const auto zero=_mm_setzero_si128();
    if(fmt<2) {
        uint32_t bits=0;
        std::memcpy(&bits,q,n);
        x=_mm_cvtsi32_si128(static_cast<int>(bits));
        x=_mm_unpacklo_epi8(x,fmt==1?_mm_cmpgt_epi8(zero,x):zero);
    } else {
        uint32_t low;
        std::memcpy(&low,q,4);
        uint32_t high=0;
        if(n==3) std::memcpy(&high,q+4,2);
        x=_mm_set_epi32(0,0,static_cast<int>(high),static_cast<int>(low));
        x=_mm_or_si128(_mm_slli_epi16(x,8),_mm_srli_epi16(x,8));
    }
    x=_mm_unpacklo_epi16(x,(fmt&1)?_mm_cmpgt_epi16(zero,x):zero);
    const auto f=_mm_mul_ps(_mm_cvtepi32_ps(x),_mm_set1_ps(scale));
    alignas(16) float tmp[4];
    _mm_store_ps(tmp,f);
    std::memcpy(out,tmp,n*sizeof(float));
    return true;
#else
    (void)q;(void)fmt;(void)n;(void)scale;(void)out;
    return false;
#endif
}
} // namespace uc_vertex
#undef UC_VERTEX_SSE2
