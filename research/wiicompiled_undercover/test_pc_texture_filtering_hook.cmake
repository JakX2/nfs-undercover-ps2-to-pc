# Original-free test of the actual CMake rewrite; run with cmake -P and a C++17 compiler.
cmake_minimum_required(VERSION 3.20)
if(NOT DEFINED TEST_DIR OR NOT DEFINED CXX)
    message(FATAL_ERROR "Specify -DTEST_DIR=<scratch> -DCXX=<clang++ or g++>")
endif()
file(MAKE_DIRECTORY "${TEST_DIR}")
set(UC_PC_HOST ON)
file(READ "${CMAKE_CURRENT_LIST_DIR}/test_pc_texture_filtering_hook.cpp.in" _uc_video)
include("${CMAKE_CURRENT_LIST_DIR}/pc_anisotropy.cmake")
include("${CMAKE_CURRENT_LIST_DIR}/pc_texture_filtering.cmake")
file(WRITE "${TEST_DIR}/fixture.cpp" "${_uc_video}")
file(WRITE "${TEST_DIR}/pc_settings.h" "#pragma once\nstruct {int anisotropy=16;bool trilinear=false;} uc_pc_settings;\n")
execute_process(COMMAND "${CXX}" -std=c++17 -Wall -Wextra -Werror
    -I "${TEST_DIR}" -I "${CMAKE_CURRENT_LIST_DIR}" ${SANITIZER_FLAGS}
    "${TEST_DIR}/fixture.cpp" -o "${TEST_DIR}/fixture.exe" COMMAND_ERROR_IS_FATAL ANY)
execute_process(COMMAND "${TEST_DIR}/fixture.exe" COMMAND_ERROR_IS_FATAL ANY)
message(STATUS "UC_TF + UC_AF hook fixture passed")
