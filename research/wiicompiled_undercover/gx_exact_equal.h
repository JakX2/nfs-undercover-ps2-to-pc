#pragma once
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <cstdlib>
#if (defined(__x86_64__) || defined(__i386__)) && (defined(__clang__) || defined(__GNUC__))
#include <immintrin.h>
#define UC_EQUAL_AVX2 1
#else
#define UC_EQUAL_AVX2 0
#endif
namespace uc_exact {
using Equal = bool(*)(const uint8_t*,const uint8_t*,size_t);
inline bool baseline(const uint8_t* a,const uint8_t* b,size_t n) {
    return n==0 || std::memcmp(a,b,n)==0;
}
#if UC_EQUAL_AVX2
__attribute__((target("avx2"))) inline bool avx2(const uint8_t* a,const uint8_t* b,size_t n) {
    while(n>=128) {
        const auto d0=_mm256_xor_si256(_mm256_loadu_si256(reinterpret_cast<const __m256i*>(a)),_mm256_loadu_si256(reinterpret_cast<const __m256i*>(b)));
        const auto d1=_mm256_xor_si256(_mm256_loadu_si256(reinterpret_cast<const __m256i*>(a+32)),_mm256_loadu_si256(reinterpret_cast<const __m256i*>(b+32)));
        const auto d2=_mm256_xor_si256(_mm256_loadu_si256(reinterpret_cast<const __m256i*>(a+64)),_mm256_loadu_si256(reinterpret_cast<const __m256i*>(b+64)));
        const auto d3=_mm256_xor_si256(_mm256_loadu_si256(reinterpret_cast<const __m256i*>(a+96)),_mm256_loadu_si256(reinterpret_cast<const __m256i*>(b+96)));
        const auto d=_mm256_or_si256(_mm256_or_si256(d0,d1),_mm256_or_si256(d2,d3));
        if(!_mm256_testz_si256(d,d)) return false;
        a+=128;b+=128;n-=128;
    }
    return baseline(a,b,n);
}
#endif
inline bool supported() {
#if UC_EQUAL_AVX2
    return __builtin_cpu_supports("avx2");
#else
    return false;
#endif
}
inline Equal choose(bool requested) {
#if UC_EQUAL_AVX2
    if(requested && supported()) return avx2;
#else
    (void)requested;
#endif
    return baseline;
}
inline bool requested() {
    const char* s=std::getenv("UC_GX_EXACT_AVX2");
    return s && std::strcmp(s,"1")==0;
}
inline bool equal(const uint8_t* a,const uint8_t* b,size_t n) {
    static const Equal large=choose(requested());
    return n>=4096?large(a,b,n):baseline(a,b,n);
}
} // namespace uc_exact
#undef UC_EQUAL_AVX2
