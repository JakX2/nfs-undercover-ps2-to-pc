#include "pc_control_text.h"
#include <cassert>
#include <string>
#include <unordered_map>
int main(){
 constexpr uint32_t obj=0x81000000, eng=0x81001000, engine=0x81002000,node=0x81003000,name=0x81004000;
 std::unordered_map<uint32_t,uint32_t> m{{obj+12,0x176e9a},{obj+16,0xd71d18c6},{obj+24,2},{0x8070ba10,eng},{eng,engine},{engine+224,node},{node+32,1},{node+12,name},{node+4,0}};
 auto read=[&](uint32_t a){return m.at(a);};
 auto candidate=[&]{return uc_pc_unused_control_candidate(obj,read);};
 assert(candidate());m[obj+12]++;assert(!candidate());m[obj+24]=1;
 const uint32_t ids[][5]={{0x176e5b,0x1775ce,0x177560,0x1774f2,0x177483},{0x176e5c,0x1775cf,0x177561,0x1774f3,0x177484},{0x176e5d,0x1775d0,0x177562,0x1774f4,0x177485}};
 const uint32_t hashes[]={0x56581e34,0x254a74f5,0xfeccb20b};
 for(int i=0;i<3;i++)for(auto id:ids[i]){m[obj+12]=id;m[obj+16]=hashes[i];assert(candidate());m[obj+16]^=1;assert(!candidate());}
 m[obj+12]=0x176e07;m[obj+16]=hashes[0];assert(!candidate());
 assert(!uc_pc_unused_control_candidate(obj+1,read));assert(!uc_pc_unused_control_candidate(0x817ffffc,read));
 std::string package="FeControllerConfig_Rev.fng";
 auto r8=[&](uint32_t a){return uint8_t(package.c_str()[a-name]);};
 assert(uc_pc_package_in_control(read,r8,"FeControllerConfig_Rev.fng"));assert(!uc_pc_loading_in_control(read,r8));package="Loading.fng";assert(uc_pc_loading_in_control(read,r8));assert(!uc_pc_package_in_control(read,r8,"FeControllerConfig_Rev.fng"));
 std::puts("UC_UNUSED_CALLOUT_TEST passed");
}
