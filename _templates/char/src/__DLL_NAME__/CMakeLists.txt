# __PROJECT_NAME__/src/__DLL_NAME__/CMakeLists.txt
set(PROJECT_NAME __DLL_NAME__)

################################################################################
# Compile definitions
################################################################################
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -Wall -std=c++17 -pthread -g -march=native")
set(CMAKE_CXX_FLAGS_DEBUG   "$ENV{CXXFLAGS} -O0 -Wall -g -ggdb")
set(CMAKE_CXX_FLAGS_RELEASE "$ENV{CXXFLAGS} -O2 -DNDEBUG")
# char 版本：不启用 -DUNICODE -D_UNICODE，使用窄字符 API
# 本目标编译时定义 BUILDING_DLL：使公共头里的 DLL_API 解析为 dllexport
add_definitions(-DBUILDING_DLL)

################################################################################
# Include directories (允许在本目录下新建 include/ 存放内部头文件)
################################################################################
include_directories(${PROJECT_SOURCE_DIR}/__DLL_NAME__/include)

################################################################################
# Source Files (递归扫描 .cpp/.hpp/.h/.c，自动收录任意内部实现子目录)
################################################################################
file(GLOB_RECURSE SRC_FILES CONFIGURE_DEPENDS
    "${PROJECT_SOURCE_DIR}/__DLL_NAME__/*.cpp"
    "${PROJECT_SOURCE_DIR}/__DLL_NAME__/*.hpp"
    "${PROJECT_SOURCE_DIR}/__DLL_NAME__/*.h"
    "${PROJECT_SOURCE_DIR}/__DLL_NAME__/*.c"
)

################################################################################
# Target (SHARED => .dll)
################################################################################
add_library(${PROJECT_NAME} SHARED ${SRC_FILES})

# 去掉 lib 前缀，输出 __DLL_NAME__.dll 而不是 lib__DLL_NAME__.dll
set_target_properties(${PROJECT_NAME} PROPERTIES PREFIX "")
