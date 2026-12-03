cmake_minimum_required(VERSION 3.24)
project(robinson_wrapper C)
if(NOT CMAKE_SIZEOF_VOID_P EQUAL 4)
  message(FATAL_ERROR "The game is 32-bit: configure with -A Win32")
endif()
set(CMAKE_MSVC_RUNTIME_LIBRARY "MultiThreaded$<$<CONFIG:Debug>:Debug>")

# Our own DirectDraw (2D): the ddraw.dll that goes next to Roby.exe; Ngi32.dll loads it.
add_library(ddraw SHARED src/dd_main.c src/ddraw.c src/surface.c src/present.c src/log.c src/ddraw.def)
set_target_properties(ddraw PROPERTIES RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/ddraw ARCHIVE_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/ddraw)
target_compile_definitions(ddraw PRIVATE WIN32_LEAN_AND_MEAN _CRT_SECURE_NO_WARNINGS)
target_compile_options(ddraw PRIVATE /W3 /utf-8)
target_link_libraries(ddraw PRIVATE dxguid psapi d3d11 dxgi)

# Robinson.exe: writes config.dat for the game folder and starts Roby.exe.
add_executable(launcher WIN32 ../launcher/launcher.c)
set_target_properties(launcher PROPERTIES OUTPUT_NAME Robinson RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/launcher)
target_compile_definitions(launcher PRIVATE _CRT_SECURE_NO_WARNINGS)
target_compile_options(launcher PRIVATE /W3 /utf-8)
