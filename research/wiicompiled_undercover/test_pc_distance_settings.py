#!/usr/bin/env python3
"""Exercise the actual opt-in CMake hooks with synthetic CPU state, not game code.

Requires CMake, Ninja, clang++ with ASan/UBSan, and Python 3.
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
MOCK = r'''#pragma once
#include <cstdint>
#include <cstring>
struct PPCContext { uint32_t r[32]{}; double f[32]{}, ps1[32]{}; };
extern float input;
extern uint32_t view_id;
inline uint32_t ld32(uint32_t a) {
    if(a==8) return 100;
    if(a==108) return view_id;
    uint32_t b; std::memcpy(&b,&input,4); return b;
}
inline float as_f32(uint32_t b) { float f; std::memcpy(&f,&b,4); return f; }
void f_800173A0(PPCContext&);
void unrelated(PPCContext&);
void f_803C1590(PPCContext&);
'''
MAIN = r'''#include "mock.h"
#include "pc_settings.h"
#include <cassert>
#include <cmath>
#include <cstdlib>
#include <limits>
#include <sstream>
float input;
uint32_t view_id=1;
int main(int argc, char** argv) {
    assert(argc==5);
    auto read=[](const char* s){std::istringstream in(s); return uc_read_settings(in);};
    auto orig=read("scale = 3\nvehicle_detail = high\n");
    assert(orig.scale==3 && orig.vehicle_detail_high && orig.scenery_distance==1 && orig.traffic_spawn_distance==1);
    for(const char* s : {"1","1.5","2","2.5","3"}) {
        auto c=read((std::string("scenery_distance = ")+s+"\n").c_str());
        assert(c.scenery_distance==std::fmin(2.0,std::atof(s)));
    }
    for(const char* s : {"1","1.25","1.5","2","2.5","3"}) {
        auto c=read((std::string("traffic_spawn_distance = ")+s+"\n").c_str());
        assert(c.traffic_spawn_distance==std::fmin(2.0,std::atof(s)));
    }
    for(const char* s:{"scenery_distance=1.25","scenery_distance=nan","traffic_spawn_distance=inf",
        "traffic_spawn_distance=0","traffic_spawn_distance=2.50","traffic_spawn_distance=3.5","scenery_distance=4",
        "traffic_spawn_distance=1\ntraffic_spawn_distance=2"}) {
        bool threw=false;
        try{(void)read(s);}catch(const std::runtime_error&){threw=true;}
        assert(threw);
    }
    uc_pc_settings=read((std::string("traffic_spawn_distance = ")+argv[1]+"\nscenery_distance = "+argv[3]+"\n").c_str());
    const double factor=std::atof(argv[2]);
    PPCContext c; unrelated(c); assert(c.f[0]==123);
    for(float v: {130.f,160.f,180.f,40.f,20.f,0.f,-1.f,400.f,500.f,
                  std::numeric_limits<float>::infinity(),std::numeric_limits<float>::quiet_NaN()}) {
        input=v; f_800173A0(c);
        const float expected=(v>20 && v<=400/factor)?float(v*factor):v;
        if(std::isnan(expected)) assert(std::isnan(c.f[2]) && std::isnan(c.ps1[2]));
        else assert(c.f[2]==expected && c.ps1[2]==expected);
    }
    const double scenic=std::atof(argv[4]);
    input=20; c.r[26]=8;
    for(uint32_t v : {1u,2u}) {
        view_id=v;
        for(float score: {0.f,-1.f,12.f,20.f,100.f,std::numeric_limits<float>::max(),
                          std::numeric_limits<float>::infinity(),std::numeric_limits<float>::quiet_NaN()}) {
            c.f[31]=score;c.ps1[31]=99;f_803C1590(c);
            const float expected=(v==1 && scenic!=1 && score>0 &&
                score<=double(std::numeric_limits<float>::max())/scenic)?float(score*scenic):score;
            if(std::isnan(expected)) assert(std::isnan(c.f[31]));
            else assert(c.f[31]==expected);
            assert(c.ps1[31]==99 && c.f[0]==20);
        }
    }
}
'''
CMAKE = '''cmake_minimum_required(VERSION 3.20)
project(probe LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 17)
add_compile_options(-Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all)
add_link_options(-fsanitize=address,undefined)
add_library(recomp STATIC recomp_0.cpp)
set(UC_PC_HOST ON)
include(pc_scenery_distance.cmake)
include(pc_traffic_spawn.cmake)
add_executable(test main.cpp)
target_link_libraries(test PRIVATE recomp)
'''


def anchor(path):
    # Reuse only the published patch contract, not any private translated file.
    return path.read_text().split("set(anchor [=[", 1)[1].split("]=])", 1)[0].lstrip("\n")


def main():
    clean = os.environ.copy()
    for key in ("UC_TRAFFIC_SPAWN_DISTANCE", "UC_SCENERY_DISTANCE"):
        clean.pop(key, None)
    with tempfile.TemporaryDirectory(prefix="uc-distance-") as directory:
        work = Path(directory)
        for name in ("pc_settings.h", "pc_traffic_spawn.cmake", "pc_scenery_distance.cmake"):
            shutil.copyfile(ROOT / name, work / name)
        traffic = anchor(work / "pc_traffic_spawn.cmake")
        scenery = anchor(work / "pc_scenery_distance.cmake")
        (work / "mock.h").write_text(MOCK)
        (work / "main.cpp").write_text(MAIN)
        (work / "CMakeLists.txt").write_text(CMAKE)
        (work / "recomp_0.cpp").write_text('#include "mock.h"\n'
            'void f_800173A0(PPCContext& c) {\n' + traffic +
            '\n}\nvoid unrelated(PPCContext& c) { c.f[0] = 123; }\n'
            'void f_803C1590(PPCContext& c) {\n    goto L_803C16FC;\n' +
            scenery + '\n}\n')

        def run(*args, env=clean):
            subprocess.run(args, cwd=work, env=env, check=True)

        def configure(name, mode):
            run("cmake", "-S", ".", "-B", name, "-G", "Ninja",
                "-DCMAKE_CXX_COMPILER=clang++", "-DUC_PC_SCENERY_DISTANCE=" + mode,
                "-DUC_PC_TRAFFIC_SPAWN=" + mode)
            run("cmake", "--build", name)

        def test(name, *args, env=clean):
            binary = work / name / ("test.exe" if os.name == "nt" else "test")
            run(str(binary), *args, env=env)

        configure("on", "ON")
        for t in ("1", "1.25", "1.5", "2", "2.5", "3"):
            for s in ("1", "1.5", "2", "2.5", "3"):
                test("on", t, str(min(float(t), 2)), s, str(min(float(s), 2)))
        test("on", "2", "2", "2", "2", env=dict(clean,
             UC_TRAFFIC_SPAWN_DISTANCE="3", UC_SCENERY_DISTANCE="2.5"))
        test("on", "2", "2", "2", "2", env=dict(clean,
             UC_TRAFFIC_SPAWN_DISTANCE="2.5", UC_SCENERY_DISTANCE="3"))
        test("on", "2", "1", "2", "1", env=dict(clean,
             UC_TRAFFIC_SPAWN_DISTANCE="4", UC_SCENERY_DISTANCE="4"))
        test("on", "2", "1", "2", "1", env=dict(clean,
             UC_TRAFFIC_SPAWN_DISTANCE="1", UC_SCENERY_DISTANCE="1"))
        test("on", "2", "1", "2", "1", env=dict(clean,
             UC_TRAFFIC_SPAWN_DISTANCE="bad", UC_SCENERY_DISTANCE="bad"))
        configure("off", "OFF")
        test("off", "3", "1", "3", "1")
    print("UC_DISTANCE_SETTINGS synthetic tests passed")


if __name__ == "__main__":
    main()
