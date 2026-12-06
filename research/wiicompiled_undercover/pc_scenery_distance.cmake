# Opt-in RX9E69 experiment. Do not patch shared SDA constants or archives.
option(UC_PC_SCENERY_DISTANCE "Build experimental primary-view scenery scaling" OFF)
if(NOT UC_PC_SCENERY_DISTANCE)
    return()
endif()
if(NOT UC_PC_HOST)
    message(FATAL_ERROR "UC_PC_SCENERY_DISTANCE requires UC_PC_HOST")
endif()
get_target_property(sources recomp SOURCES)
set(owner "")
set(start "void f_803C1590(PPCContext& c) {")
foreach(src IN LISTS sources)
    get_filename_component(name "${src}" NAME)
    if(NOT name MATCHES "^(recomp_[0-9]+|uc_pc_[A-Za-z0-9_]+)[.]cpp$")
        continue()
    endif()
    if(IS_ABSOLUTE "${src}")
        set(path "${src}")
    else()
        set(path "${CMAKE_CURRENT_SOURCE_DIR}/${src}")
    endif()
    file(READ "${path}" candidate)
    string(REPLACE "\r\n" "\n" candidate "${candidate}")
    string(FIND "${candidate}" "${start}" pos)
    if(pos LESS 0)
        continue()
    endif()
    if(NOT owner STREQUAL "")
        message(FATAL_ERROR "Duplicate scenery distance owner")
    endif()
    set(owner "${src}")
    set(source "${candidate}")
endforeach()
if(owner STREQUAL "")
    message(FATAL_ERROR "Scenery distance owner not found")
endif()
string(FIND "${source}" "${start}" pos)
string(SUBSTRING "${source}" ${pos} -1 tail)
string(FIND "${tail}" "\n}\n" end)
if(end LESS 0)
    message(FATAL_ERROR "Scenery distance function boundary missing")
endif()
math(EXPR length "${end}+2")
string(SUBSTRING "${tail}" 0 ${length} fn)
# Verified original instruction at 803C16FC: lfs f0,-22548(r2).
# Branch join follows the projected-size calculation, before its first cutoff.
set(anchor [=[
L_803C16FC:
    { uint32_t ea = (c.r[2] + 0xFFFFA7ECu); { double v = (double)as_f32(ld32(ea)); c.f[0] = v; c.ps1[0] = v; } }]=])
string(FIND "${fn}" "${anchor}" first)
string(FIND "${fn}" "${anchor}" last REVERSE)
if(first LESS 0 OR NOT first EQUAL last)
    message(FATAL_ERROR "Scenery distance anchor mismatch; use pinned no-comments translation")
endif()
set(injection [=[
    {
        static const double factor = [] {
            const double value = uc_distance_override("UC_SCENERY_DISTANCE",
                uc_pc_settings.scenery_distance, false);
            std::fprintf(stderr, "UC_SCENERY_DISTANCE factor=%.2f\n", value);
            return value;
        }();
        // View ID 1 only; preserve secondary views, zero rejects and nonfinite scores.
        if (factor != 1.0 && c.f[0] == 20.0 && c.f[31] > 0.0 &&
            c.f[31] <= static_cast<double>(std::numeric_limits<float>::max()) / factor) {
            const uint32_t view = ld32(c.r[26]);
            if (view && ld32(view + 8u) == 1u) {
                c.f[31] = static_cast<float>(c.f[31] * factor);
                static const bool reported = [] {
                    std::fprintf(stderr, "UC_SCENERY_DISTANCE applied factor=%.2f\n", factor);
                    return true;
                }();
                (void)reported;
            }
        }
    }]=])
string(REPLACE "${anchor}" "${anchor}${injection}" patched "${fn}")
string(REPLACE "${fn}" "${patched}" source "${source}")
string(PREPEND source "#include \"pc_settings.h\"\n#include <cstdio>\n#include <limits>\n")
set(output "${CMAKE_CURRENT_BINARY_DIR}/uc_pc_scenery_distance.cpp")
file(CONFIGURE OUTPUT "${output}" CONTENT "${source}" @ONLY)
list(REMOVE_ITEM sources "${owner}")
set_property(TARGET recomp PROPERTY SOURCES "${sources}")
target_sources(recomp PRIVATE "${output}")
target_include_directories(recomp PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${CMAKE_CURRENT_LIST_DIR}")
message(STATUS "UC_PC_SCENERY_DISTANCE: opt-in 1.5/2/2.5/3 projected-size scaling, original by default")
