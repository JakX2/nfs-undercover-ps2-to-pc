cmake_minimum_required(VERSION 3.21)
project(WiiV960SecondOriginalFreeAckWitness LANGUAGES CXX)

# The private-like header holds synthetic addresses ONLY, never original
# game instructions, symbols, registers or asset bytes.
configure_file(
  "${CMAKE_CURRENT_LIST_DIR}/../synthetic_second_ack_expectations_v959.h"
  "${CMAKE_CURRENT_BINARY_DIR}/v958_private_second_ack.h"
  COPYONLY
)
foreach(MODE IN ITEMS guest_only legacy)
  add_executable(v960_ack_${MODE}
    "${CMAKE_CURRENT_LIST_DIR}/../test_second_ack_live_v959.cpp"
  )
  target_compile_features(v960_ack_${MODE} PRIVATE cxx_std_20)
  target_include_directories(v960_ack_${MODE} PRIVATE
    "${CMAKE_CURRENT_BINARY_DIR}"
    "${CMAKE_CURRENT_LIST_DIR}/.."
  )
  if(MODE STREQUAL "guest_only")
    target_compile_definitions(v960_ack_${MODE} PRIVATE UNDERCOVER_WII_GUEST_ONLY_DISPATCH=1)
  else()
    target_compile_definitions(v960_ack_${MODE} PRIVATE UNDERCOVER_WII_GUEST_ONLY_DISPATCH=0)
  endif()
  if(MSVC)
    target_compile_options(v960_ack_${MODE} PRIVATE /W4 /EHsc)
  endif()
endforeach()
