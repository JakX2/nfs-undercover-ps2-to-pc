# Early Wii strap-screen skip

RX9E69 owner ELF SHA256 fd9681f2b06e961667bcad2eea6aaf6c762e0f30d666376d1ebb5f2946455ab0.
Original DOL SHA256 16a09adcf1987c1f3617d10f3a1cb830f32886afb583f9f8f88e0963ae5fe1f4.
BootRetraceCallback at 803505D0 calls the previous retrace callback first,
checks AbortBootRetraceCallback, mObj and its readiness byte (+17),
handles disc-error timing, then dispatches the warning state. The original
state 3 includes a 20,000 ms automatic dismissal condition. State 5 uses
framesBlack, setting object byte +18 after more than four black frames.
InitializeEverything and LoadFrontend observe +18 and call the original
destructor; they are not patched.

With UC_PC_HOST=ON the private build replaces recomp_105.cpp with a
build-local copy containing a single guarded state selection at 80350720.
The entire original translated callback is fingerprinted before changing it.
No guest executable bytes are modified and no translated source is committed.
skip_wii_warnings=on selects original state 5 from states 0 through 4
after the readiness and disc-error guards; off is the default.
Original chained callback, black rendering, GX submission, VI flips,
completion flag and cleanup are retained. The test reaches completion
on the sixth eligible retrace from a zero framesBlack counter.
Actual startup speedup depends on overlapping loading.

Separate FEWiiStrapScreen functions at 80462F40 and 804630C8
coordinate streaming texture loads, notification scripts, and EA logo
loading. Dismiss at 804633E4 marks DoneShowingWiiStrapScreen and
unloads texture; DoneLoadingLogoTexture at 804632A4 coordinates
the logo flag. Do not bypass these callbacks or force their flags
until the resource lifetimes and event sequence are verified.
This patch does not change that frontend path.

Validation: regenerated actual owner ELF with pinned local WiiKit
--no-comments (27944 units, 27986 entries, 174 output files).
CMake fingerprint and source substitution passed, full changed shard
compiled Clang 17 Release in an isolated target with a stand-in header
containing the same skip_wii_warnings flag. Extracted the actual patched
callback privately, linked pinned runtime/mem.cpp and test stubs for
its time, renderer and chained callbacks. O2 and O1 ASan/UBSan tests
passed after correcting the initial test expectation from five to six
eligible retraces. Covered disabled initial wait, six eligible black
frames, register/stack restoration, all four early guards and recovery
after disc error. Stubs check calls, not actual rendering or loading.
The settings parser and integration changes were source-checked but
not rebuilt together in this environment. Full Windows link, startup,
visual and timing validation are pending. Exact fingerprint mismatch
is a hard configure error, not a reason to bypass the identity check.

Reproduce private callback test on Linux after generating build:
extract from generated uc_pc_startup.cpp starting with
'void f_803505D0(PPCContext& c) {' through its first newline-closing-brace-newline;
prepend includes pc_settings.h and funcs.h to the extracted local cpp.
Compile test_boot_retrace.cpp, extracted callback and pinned runtime/mem.cpp
with C++20 and include paths to this directory, generated funcs.h and
runtime. Do not publish extracted callback or compiled game code.
