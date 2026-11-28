cmake_minimum_required(VERSION 3.21)
project(WiiV949SecondVectorNativeWindowsWitness LANGUAGES CXX)

# Compile the original-free V940 vector/trampoline witness with MSVC
# for both native dispatcher tick policies. No game code or assets.
set(WITNESS "${CMAKE_CURRENT_LIST_DIR}/../test_second_vector_v940.cpp")
foreach(MODE IN ITEMS guest_only legacy)
  add_executable(v949_witness_${MODE} "${WITNESS}")
  target_compile_features(v949_witness_${MODE} PRIVATE cxx_std_20)
  target_include_directories(v949_witness_${MODE} PRIVATE "${CMAKE_CURRENT_LIST_DIR}/..")
  if(MODE STREQUAL "guest_only")
    target_compile_definitions(v949_witness_${MODE} PRIVATE UNDERCOVER_WII_GUEST_ONLY_DISPATCH=1)
  else()
    target_compile_definitions(v949_witness_${MODE} PRIVATE UNDERCOVER_WII_GUEST_ONLY_DISPATCH=0)
  endif()
  if(MSVC)
    target_compile_options(v949_witness_${MODE} PRIVATE /W4 /EHsc)
  endif()
endforeach()
