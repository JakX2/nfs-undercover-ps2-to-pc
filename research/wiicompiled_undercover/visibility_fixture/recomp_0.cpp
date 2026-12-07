#include "context.h"
void f_803BDA7C(PPCContext& c) {
    c.r[3]=11;
}
void orig_803C1BEC(PPCContext& c) {
    if(c.r[3]==11) {c.r[3]=42;return;}
    c.r[3]=5;
}
