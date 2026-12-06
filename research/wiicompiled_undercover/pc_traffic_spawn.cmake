# Opt-in RX9E69 traffic radius experiment. No changes to density or resources.
option(UC_PC_TRAFFIC_SPAWN "Build experimental civilian traffic spawn radius scaling" OFF)
if(NOT UC_PC_TRAFFIC_SPAWN)
    return()
endif()
if(NOT UC_PC_HOST)
    message(FATAL_ERROR "UC_PC_TRAFFIC_SPAWN requires UC_PC_HOST")
endif()
function(uc_patch_traffic_spawn)
    get_target_property(sources recomp SOURCES)
    set(owner "")
    set(start "void f_800173A0(PPCContext& c) {")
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
            message(FATAL_ERROR "Duplicate traffic surveyor owner")
        endif()
        set(owner "${src}")
        set(source "${candidate}")
    endforeach()
    if(owner STREQUAL "")
        message(FATAL_ERROR "Traffic surveyor owner not found")
    endif()
    string(FIND "${source}" "${start}" pos)
    string(SUBSTRING "${source}" ${pos} -1 tail)
    string(FIND "${tail}" "\n}\n" end)
    if(end LESS 0)
        message(FATAL_ERROR "Traffic surveyor function boundary missing")
    endif()
    math(EXPR length "${end}+2")
    string(SUBSTRING "${tail}" 0 ${length} fn)
    # Original 80017400 loads the live spawn radius, before deriving all three bounds.
    set(anchor [=[    { uint32_t ea = (c.r[13] + 0xFFFF8074u); { double v = (double)as_f32(ld32(ea)); c.f[2] = v; c.ps1[2] = v; } }]=])
    string(FIND "${fn}" "${anchor}" first)
    string(FIND "${fn}" "${anchor}" last REVERSE)
    if(first LESS 0 OR NOT first EQUAL last)
        message(FATAL_ERROR "Traffic surveyor radius load mismatch; use pinned no-comments translation")
    endif()
    set(injection [=[
    {
        static const double factor = [] {
            const double value = uc_distance_override("UC_TRAFFIC_SPAWN_DISTANCE",
                uc_pc_settings.traffic_spawn_distance, true);
            std::fprintf(stderr, "UC_TRAFFIC_SPAWN factor=%.2f\n", value);
            return value;
        }();
        const double original = c.f[2];
        // Only positive, plausible finite radii; cap experimental center at 400.
        if (factor != 1.0 && original > 20.0 && original <= 400.0 / factor) {
            const float scaled = static_cast<float>(original * factor);
            c.f[2] = c.ps1[2] = scaled;
            static const bool reported = [original, scaled] {
                std::fprintf(stderr, "UC_TRAFFIC_SPAWN applied original=%.2f center=%.2f\n", original, double(scaled));
                return true;
            }();
            (void)reported;
        } else if (factor != 1.0 && original > 400.0 / factor && original <= 400.0) {
            static const bool guard_reported = [original] {
                std::fprintf(stderr, "UC_TRAFFIC_SPAWN guard original=%.2f requested=%.2f cap=400.00; retaining original\n", original, original * factor);
                return true;
            }();
            (void)guard_reported;
        }
    }]=])
    string(REPLACE "${anchor}" "${anchor}${injection}" patched "${fn}")
    string(REPLACE "${fn}" "${patched}" source "${source}")
    string(PREPEND source "#include \"pc_settings.h\"\n#include <cstdio>\n")
    set(output "${CMAKE_CURRENT_BINARY_DIR}/uc_pc_traffic_spawn.cpp")
    file(CONFIGURE OUTPUT "${output}" CONTENT "${source}" @ONLY)
    list(REMOVE_ITEM sources "${owner}")
    set_property(TARGET recomp PROPERTY SOURCES "${sources}")
    target_sources(recomp PRIVATE "${output}")
    target_include_directories(recomp PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${CMAKE_CURRENT_LIST_DIR}")
endfunction()
uc_patch_traffic_spawn()
message(STATUS "UC_PC_TRAFFIC_SPAWN: optional 1.25/1.5/2/2.5/3 civilian spawn-radius scaling")
