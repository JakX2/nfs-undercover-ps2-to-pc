#include "pc_car_lod.h"
unsigned body_mode() { return static_cast<unsigned>(uc_car_lod::mode()); }
bool known_tires() { return uc_car_lod::known_tire_a_enabled(); }
bool pilot_b() { return uc_car_lod::tire_pilot_enabled(); }
bool pilot_a() { return uc_car_lod::tire_a_pilot_enabled(); }
