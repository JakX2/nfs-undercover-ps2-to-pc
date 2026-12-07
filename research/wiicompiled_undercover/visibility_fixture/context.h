#pragma once
#include <cstdint>
struct PPCContext {uint32_t r[32]{};uint32_t lr=0;};
void f_803BDA7C(PPCContext& c);
void orig_803C1BEC(PPCContext& c);
void f_803C1ED4(PPCContext& c);
