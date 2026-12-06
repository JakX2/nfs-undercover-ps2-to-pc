cmake_minimum_required(VERSION 3.20)
if(NOT DEFINED TEST_DIR OR NOT DEFINED CXX)
    message(FATAL_ERROR "Set TEST_DIR and CXX")
endif()
file(MAKE_DIRECTORY "${TEST_DIR}/source")
set(src "${TEST_DIR}/source")
file(WRITE "${src}/hw.cpp" [=[#include <cstdint>
uint16_t vi[64]{};
void mock_irq(uint32_t off){vi[off/2]=0x8000;}
void vi_write(uint32_t off, uint16_t v) {
    vi[off / 2] = v;
}
]=])
file(WRITE "${src}/recomp_0.cpp" [=[#include <cassert>
#include "pc_vi_commit.h"
using namespace uc_vi_commit;
struct PPCContext {uint32_t lr=0;bool position=false,late=false;};
void mock_irq(uint32_t);
void vi_write(uint32_t,uint16_t);
uint32_t observed=0;
void f_8052A51C(PPCContext&){observed=committed.load();}
void f_80534804(PPCContext& c) {
    if(c.position){mock_irq(0x38);vi_write(0x38,0);goto L_80534FFC;}
    mock_irq(0x30);vi_write(0x30,0);goto L_80534928;
L_80534928:
    if(c.late){++published;mock_irq(0x30);vi_write(0x30,0);}
    goto L_80534D4C;
L_80534D4C:
    c.lr = 0x80534D54u; f_8052A51C(c);
    goto L_80534FFC;
L_80534FFC:
    return;
}
int main(){
    const bool on=enabled();PPCContext c;
    published=1;f_80534804(c);assert(observed==(on?1u:0u));assert(!current);
    published=2;c.position=true;f_80534804(c);assert(committed==(on?1u:0u));assert(!current);
    c.position=false;c.late=true;f_80534804(c);assert(published==3&&observed==(on?1u:0u));assert(!current);
    c.late=false;f_80534804(c);assert(observed==(on?3u:0u));assert(!current);
}
]=])
file(WRITE "${src}/CMakeLists.txt" "cmake_minimum_required(VERSION 3.20)\nproject(vi_commit_fixture LANGUAGES CXX)\nset(CMAKE_CXX_STANDARD 17)\nset(UC_PC_HOST ON)\nset(UC_RENDERER_PERF ON)\nset(UC_PC_VI_COMMIT_SYNC ON)\nset(WIIKIT_RUNTIME \"${src}\")\nadd_library(wiikit_hw OBJECT \"${src}/hw.cpp\")\nadd_library(recomp OBJECT \"${src}/recomp_0.cpp\")\ninclude(\"${CMAKE_CURRENT_LIST_DIR}/pc_vi_commit_guest.cmake\")\nadd_executable(fixture)\ntarget_link_libraries(fixture PRIVATE wiikit_hw recomp)\n")
string(REPLACE ";" " " flags "${SANITIZER_FLAGS}")
execute_process(COMMAND "${CMAKE_COMMAND}" -S "${src}" -B "${TEST_DIR}/build" -DCMAKE_CXX_COMPILER=${CXX} "-DCMAKE_CXX_FLAGS=-Wall -Wextra -Werror ${flags}" COMMAND_ERROR_IS_FATAL ANY)
execute_process(COMMAND "${CMAKE_COMMAND}" --build "${TEST_DIR}/build" COMMAND_ERROR_IS_FATAL ANY)
foreach(mode 0 1)
    execute_process(COMMAND "${CMAKE_COMMAND}" -E env UC_VI_COMMIT_SYNC=${mode} "${TEST_DIR}/build/fixture${CMAKE_EXECUTABLE_SUFFIX}" COMMAND_ERROR_IS_FATAL ANY)
endforeach()
message(STATUS "VI commit guest/hardware generated hook fixture passed")
