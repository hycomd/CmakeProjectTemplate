# __PROJECT_NAME__/src/CMakeLists.txt
cmake_minimum_required(VERSION 3.12)

project(__PROJECT_NAME__ VERSION 1.0 LANGUAGES CXX)

# 默认 64 位
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -m64")

# 设置生成目录：
#   dll/exe         -> ../run
#   导入库(.dll.a)  -> ../Lib
set(LIBRARY_OUTPUT_PATH                  ${PROJECT_SOURCE_DIR}/../run/)
set(EXECUTABLE_OUTPUT_PATH               ${PROJECT_SOURCE_DIR}/../run/)
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY_DEBUG   ${PROJECT_SOURCE_DIR}/../run/)
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY_RELEASE ${PROJECT_SOURCE_DIR}/../run/)
set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY       ${PROJECT_SOURCE_DIR}/../Lib/)

# 头文件 / 导入库搜索路径
include_directories(${PROJECT_SOURCE_DIR}/../Include/)
link_directories(${PROJECT_SOURCE_DIR}/../Lib/)

add_subdirectory(__DLL_NAME__)
add_subdirectory(Test)
