# Undercover-specific SDK ABI selection for the real WiiKit host executable.
target_sources(wiiboot PRIVATE "${CMAKE_CURRENT_LIST_DIR}/undercover_layer.cpp")
