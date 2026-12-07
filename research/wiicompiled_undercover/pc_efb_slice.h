#pragma once
#include <algorithm>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <vector>

namespace uc_efb {
constexpr unsigned width=640, height=528;
constexpr size_t full_bytes=size_t(width)*height*8;
constexpr size_t packed_bytes=15u*15u*8u;
struct Slice {
    unsigned first=0, rows=height;
    uint64_t generation=0; // zero denotes a full CPU snapshot
    unsigned left=0, columns=width;
    bool contains(unsigned y) const { return y>=first && y-first<rows; }
    bool contains(unsigned x,unsigned y) const { return contains(y) && x>=left && x-left<columns; }
    bool compact() const { return generation!=0; }
    bool packed() const { return columns!=width; }
    size_t index(unsigned x,unsigned y) const { return size_t(y-first)*columns+x-left; }
    size_t bytes() const { return size_t(rows)*columns*8; }
    size_t offset() const { return packed()?full_bytes:size_t(first)*width*8; }
};
inline bool depth_hint(uint32_t a) {
    return (a&0x400000u) && ((a>>2)&0x3ffu)<width && ((a>>12)&0x3ffu)<height;
}
inline Slice around(unsigned y,uint64_t generation) {
    if(y>=height || !generation) return {};
    const unsigned first=y>7?y-7:0;
    return {first,std::min(height,y+8)-first,generation};
}
inline Slice around_xy(unsigned x,unsigned y,uint64_t generation) {
    if(x>=width || y>=height || !generation) return {};
    auto s=around(y,generation);
    s.left=x>7?x-7:0;
    s.columns=std::min(width,x+8)-s.left;
    return s;
}
inline uint32_t depth_word(float z) {
    return uint32_t(std::clamp(z,0.0f,1.0f)*16777215.0f);
}
inline void decode(const std::vector<uint32_t>& words,std::vector<uint32_t>& color,std::vector<uint32_t>& depth) {
    const size_t n=words.size()/2;
    color.resize(n); depth.resize(n);
    for(size_t i=0;i<n;++i) {
        color[i]=words[i*2];
        float z; std::memcpy(&z,&words[i*2+1],4);
        depth[i]=depth_word(z);
    }
}
inline bool matches(const Slice& s,const std::vector<uint32_t>& compact,const std::vector<uint32_t>& full) {
    if(!s.rows || !s.columns || s.first>=height || s.rows>height-s.first ||
       s.left>=width || s.columns>width-s.left || compact.size()!=size_t(s.rows)*s.columns || full.size()!=size_t(width)*height) return false;
    for(unsigned y=0;y<s.rows;++y) {
        auto a=compact.begin()+size_t(y)*s.columns;
        if(!std::equal(a,a+s.columns,full.begin()+size_t(s.first+y)*width+s.left)) return false;
    }
    return true;
}
} // namespace uc_efb

// Implemented in the renderer; callers serialize snapshot ownership as before.
bool uc_video_efb_hint(std::vector<uint32_t>&,std::vector<uint32_t>&,uint32_t,uc_efb::Slice&);
bool uc_video_efb_expand(std::vector<uint32_t>&,std::vector<uint32_t>&,uc_efb::Slice&);
