# Owner-private translated shard: never edit or publish generated game code.
# The exact function fingerprint fails closed if the translation changes.
set(_uc_startup_name recomp_105.cpp)
get_target_property(_uc_startup_sources recomp SOURCES)
if(NOT _uc_startup_name IN_LIST _uc_startup_sources)
    message(FATAL_ERROR "Unexpected Undercover startup shard layout")
endif()
file(READ "${CMAKE_CURRENT_SOURCE_DIR}/${_uc_startup_name}" _uc_startup)
string(REPLACE "\r\n" "\n" _uc_startup "${_uc_startup}")
string(FIND "${_uc_startup}" "void f_803505D0(PPCContext& c) {" _uc_fn_start)
if(_uc_fn_start LESS 0)
    message(FATAL_ERROR "Missing Undercover boot retrace callback")
endif()
string(SUBSTRING "${_uc_startup}" ${_uc_fn_start} -1 _uc_fn_tail)
string(FIND "${_uc_fn_tail}" "\n}\n" _uc_fn_end)
if(_uc_fn_end LESS 0)
    message(FATAL_ERROR "Missing boot retrace callback boundary")
endif()
math(EXPR _uc_fn_size "${_uc_fn_end}+2")
string(SUBSTRING "${_uc_fn_tail}" 0 ${_uc_fn_size} _uc_fn)
string(SHA256 _uc_fn_sha "${_uc_fn}")
if(NOT _uc_fn_sha STREQUAL "df8d7f570c5d3b725e698bcf91231ea5f761e36af0a6bd748e13efe1e5936945")
    message(FATAL_ERROR "Unexpected translated boot retrace callback; review startup patch")
endif()
# At original PC 80350720: readiness, chained callback and disc-error
# guards have already run. Select the original terminal black-frame state.
# Keep original rendering, frame flips, completion flag and destruction.
string(REPLACE [=[    c.r[0] = ld32((c.r[13] + 0xFFFFDAACu));]=] [=[    c.r[0] = ld32((c.r[13] + 0xFFFFDAACu));
    if (uc_pc_settings.skip_wii_warnings && c.r[0] < 5u) {
        c.r[0] = 5u;
        st32((c.r[13] + 0xFFFFDAACu), c.r[0]);
    }]=] _uc_fn_new "${_uc_fn}")
if(_uc_fn_new STREQUAL _uc_fn)
    message(FATAL_ERROR "Missing startup state anchor")
endif()
string(REPLACE "${_uc_fn}" "${_uc_fn_new}" _uc_startup "${_uc_startup}")
string(PREPEND _uc_startup "#include \"pc_settings.h\"\n")
set(_uc_startup_generated "${CMAKE_CURRENT_BINARY_DIR}/uc_pc_startup.cpp")
file(CONFIGURE OUTPUT "${_uc_startup_generated}" CONTENT "${_uc_startup}" @ONLY)
list(REMOVE_ITEM _uc_startup_sources "${_uc_startup_name}")
set_property(TARGET recomp PROPERTY SOURCES "${_uc_startup_sources}")
target_sources(recomp PRIVATE "${_uc_startup_generated}")
target_include_directories(recomp PRIVATE "${CMAKE_CURRENT_SOURCE_DIR}" "${CMAKE_CURRENT_LIST_DIR}")
message(STATUS "PC startup: verified optional early strap-screen skip")
