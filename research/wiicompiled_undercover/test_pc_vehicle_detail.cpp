#include "pc_settings.h"
#include <cassert>
#include <cstdlib>
#include <cstring>
#include <sstream>
// The render policy is linked from a separate translation unit, as in the port.
unsigned body_mode();
bool known_tires();
bool pilot_b();
bool pilot_a();
int main(int argc,char** argv) {
    assert(argc==2);
    for (const char* invalid : {"vehicle_detail=HIGH", "vehicle_detail=ultra", "vehicle_detail=", "vehicle_detail=high\nvehicle_detail=default"}) {
        std::istringstream in(invalid); bool rejected=false;
        try { (void)uc_read_settings(in); } catch(const std::runtime_error&) { rejected=true; }
        assert(rejected);
    }
    std::istringstream old_config("scale=3\n");
    assert(!uc_read_settings(old_config).vehicle_detail_high);
    std::istringstream config(argv[1]);
    uc_pc_settings=uc_read_settings(config);
    const bool high=uc_pc_settings.vehicle_detail_high;
    const char* b=std::getenv("UC_PC_CAR_LOD");
    const char* t=std::getenv("UC_PC_CAR_TIRE_LOD");
    assert(body_mode()==(!b ? (high?5u:0u) : !std::strcmp(b,"traffic-a-all")?5u:!std::strcmp(b,"player-a")?2u:0u));
    assert(known_tires()==(t ? !std::strcmp(t,"known-a") : high));
    assert(pilot_b()==(t && !std::strcmp(t,"pilot-b")));
    assert(pilot_a()==(t && !std::strcmp(t,"pilot-a")));
}
