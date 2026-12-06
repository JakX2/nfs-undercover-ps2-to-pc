cmake_minimum_required(VERSION 3.20)
if(NOT DEFINED TEST_DIR OR NOT DEFINED CXX)
    message(FATAL_ERROR "Specify -DTEST_DIR=<scratch> -DCXX=<compiler>")
endif()
file(MAKE_DIRECTORY "${TEST_DIR}")
file(READ "${CMAKE_CURRENT_LIST_DIR}/test_pc_present_hook.cpp.in" _uc_video)
include("${CMAKE_CURRENT_LIST_DIR}/pc_present_perf.cmake")
file(WRITE "${TEST_DIR}/fixture.cpp" "${_uc_video}")
file(WRITE "${TEST_DIR}/renderer_shader_key.h" "#pragma once\n")
execute_process(COMMAND "${CXX}" -std=c++17 -Wall -Wextra -Werror
    -I "${TEST_DIR}" -I "${CMAKE_CURRENT_LIST_DIR}" ${SANITIZER_FLAGS}
    "${TEST_DIR}/fixture.cpp" -o "${TEST_DIR}/fixture.exe" COMMAND_ERROR_IS_FATAL ANY)
execute_process(COMMAND "${TEST_DIR}/fixture.exe" COMMAND_ERROR_IS_FATAL ANY)
message(STATUS "UC_PRESENT_PERF hook fixture passed")
