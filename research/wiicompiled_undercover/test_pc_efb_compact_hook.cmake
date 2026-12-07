cmake_minimum_required(VERSION 3.20)
if(NOT DEFINED TEST_DIR OR NOT DEFINED CXX)
    message(FATAL_ERROR "Specify -DTEST_DIR=<scratch> -DCXX=<compiler>")
endif()
file(MAKE_DIRECTORY "${TEST_DIR}")
file(READ "${CMAKE_CURRENT_LIST_DIR}/test_pc_efb_compact_hook.cpp.in" _uc_video)
include("${CMAKE_CURRENT_LIST_DIR}/pc_efb_compact_video.cmake")
file(WRITE "${TEST_DIR}/fixture.cpp" "${_uc_video}")
file(READ "${CMAKE_CURRENT_LIST_DIR}/test_pc_efb_compact_gx.cpp.in" _uc_gx)
include("${CMAKE_CURRENT_LIST_DIR}/pc_efb_compact_gx.cmake")
file(WRITE "${TEST_DIR}/gx_fixture.inc" "${_uc_gx}")
file(WRITE "${TEST_DIR}/efb_gather.h" [=[
#pragma once
bool uc_efb_enabled=true;
const bool uc_efb_verify=[] { const char* s=std::getenv("UC_EFB_VERIFY"); return s && std::strcmp(s,"1")==0; }();
GLuint uc_efb_program=4,uc_efb_buffer=5;
bool uc_efb_init(){return true;}
]=])
execute_process(COMMAND "${CXX}" -std=c++17 -Wall -Wextra -Werror -pthread
    -I "${TEST_DIR}" -I "${CMAKE_CURRENT_LIST_DIR}" ${SANITIZER_FLAGS}
    "${TEST_DIR}/fixture.cpp" -o "${TEST_DIR}/fixture.exe" COMMAND_ERROR_IS_FATAL ANY)
foreach(mode "0,0,0" "1,0,0" "1,1,0" "1,0,1")
    string(REPLACE "," ";" values "${mode}")
    list(GET values 0 compact)
    list(GET values 1 verify)
    list(GET values 2 fullverify)
    foreach(sync 0 1)
        foreach(rect 0 1)
            execute_process(COMMAND "${CMAKE_COMMAND}" -E env UC_EFB_COMPACT=${compact} UC_EFB_COMPACT_VERIFY=${verify} UC_EFB_VERIFY=${fullverify} UC_TEST_SYNC=${sync} UC_EFB_RECT=${rect}
                "${TEST_DIR}/fixture.exe" COMMAND_ERROR_IS_FATAL ANY)
        endforeach()
    endforeach()
endforeach()
message(STATUS "UC_EFB_COMPACT queue and snapshot fixture passed")
