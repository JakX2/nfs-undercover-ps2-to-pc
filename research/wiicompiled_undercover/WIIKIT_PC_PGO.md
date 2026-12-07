# Final compiler experiment: LLVM IR PGO

The owner selected minimizing frame pacing spikes under 2x traffic and
2x scenery as the final optimization target before release packaging.
Keep the working full-LTO executable from 960d0e3 as fallback.
No changes to gameplay, timing, culling, graphics or defaults in this pilot.

UC_PC_PGO=off (default), train, use. Requires UC_PC_HOST=ON,
UC_PC_LTO=all, Clang, single-config Release. Instrument recomp,
wiikit_core, wiikit_hw and wiiboot with -fprofile-generate and
-fprofile-update=atomic in train. Check compiler/profile runtime
link support at configure. Link both executable consumers with
the profile flag. linkcheck/stub's own code is not profiled.
Use -fprofile-use with an absolute nonempty existing profile file;
treat Clang out-of-date profile warnings as errors, record SHA256 and
reconfigure/rebuild when that profile changes. A successful build
does not by itself prove complete representative profile coverage.
No additional ISA requirement or fast-math.

Local validation: Linux Clang 17, llvm-profdata 17, LLD,
CMake 3.31.6, Ninja, existing synthetic LTO fixture (all mode).
Train compiled and linked both consumers; each returned success and
generated a separate PID-specific raw profile. Merge succeeded and
llvm-profdata show reported IR instrumentation, four functions,
maximum count 2. Use compiled/linked both consumers and both CTest
tests passed. A path containing spaces worked. A run of the use
binary did not emit a raw profile. Replacing the merged profile at
the same path triggered configure, changed hash and rebuilt the four
instrumented targets; both tests passed again. Missing profile and
invalid mode rejected. Switching off rebuilt without PGO compiler
or linker flags; both CTest tests passed. Linux uses
CMAKE_CXX_FLAGS=-fuse-ld=lld for its local linker issue only.
Exact tested blobs: pc_pgo.cmake
77e7b0cb8c042d24eaf87e921412f31582b7b4e5; fixture CMakeLists
aa56f20cb884e8f1bf0df1301831c250331d9ac6.

Windows CLANG64 profile runtime, real full translated executable,
profile capture/merge/use and performance remain unverified.
Profile artifacts may contain game-derived symbol names and counts;
keep private, do not commit raw or merged profiles or binaries.
Use the same clang++ and llvm-profdata toolchain version for both
builds. Normal process exit is necessary for profile flushing.
Instrumentation distorts timing; never benchmark the training binary.
Train with menus, career/free roam, races, heavy downtown traffic,
highway, pursuit and audio enabled; compare final PGO executable to
full LTO at identical settings and route, ideally repeated runs.
Use existing AVX2, EFB rect, VI commit, SMAA reuse; leave SSE2
and diagnostic traces off. Monitor repeated frames, interval stalls
and processing times; 60 FPS cap can hide gains. Existing one-second
statistics are not a per-frame percentile measurement.

Owner CLANG64 (existing build, preserve working nfs.exe and cache first):
  cmake -S /c/UC-private/build-work/generated -B /c/UC-private/build-integrated -DUC_PC_LTO=all -DUC_PC_PGO=train -DUC_PC_VISIBILITY_TRACE=OFF
  cmake --build /c/UC-private/build-integrated --target wiiboot --parallel 6
  mkdir -p /c/UC-private/pgo-training
  export LLVM_PROFILE_FILE='C:/UC-private/pgo-training/uc-%p.profraw'
  # launch via existing launcher, exit normally; collect multiple fresh raw files.
  llvm-profdata merge -o /c/UC-private/pgo-training/uc.profdata /c/UC-private/pgo-training/uc-*.profraw
  llvm-profdata show /c/UC-private/pgo-training/uc.profdata
  unset LLVM_PROFILE_FILE
  cmake -S /c/UC-private/build-work/generated -B /c/UC-private/build-integrated -DUC_PC_PGO=use -DUC_PC_PGO_PROFILE=C:/UC-private/pgo-training/uc.profdata
  cmake --build /c/UC-private/build-integrated --target wiiboot --parallel 6
  # Benchmark the use build, not train.
If any stage fails, restore saved full LTO executable (same output
name) and configure UC_PC_PGO=off before future builds. Don't change
source or build options between train/use except PGO settings.
