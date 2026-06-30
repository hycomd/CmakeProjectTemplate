# __PROJECT_NAME__/src/Test/CMakeLists.txt
set(PROJECT_NAME Test)

################################################################################
# Compile definitions
################################################################################
set(CMAKE_CXX_FLAGS "${CMAKE_CXX_FLAGS} -Wall -std=c++17 -pthread -g -march=native")
set(CMAKE_CXX_FLAGS_DEBUG   "$ENV{CXXFLAGS} -O0 -Wall -g -ggdb")
set(CMAKE_CXX_FLAGS_RELEASE "$ENV{CXXFLAGS} -O2 -DNDEBUG")
# char 版本：不启用 -DUNICODE -D_UNICODE，使用窄字符 API

################################################################################
# Source Files (递归扫描 .cpp/.hpp/.h/.c)
################################################################################
file(GLOB_RECURSE SRC_FILES CONFIGURE_DEPENDS
    "${PROJECT_SOURCE_DIR}/Test/*.cpp"
    "${PROJECT_SOURCE_DIR}/Test/*.hpp"
    "${PROJECT_SOURCE_DIR}/Test/*.h"
    "${PROJECT_SOURCE_DIR}/Test/*.c"
)

################################################################################
# Target (可执行；直接链接 __DLL_NAME__ 导入库调用其导出函数)
################################################################################
add_executable(${PROJECT_NAME} ${SRC_FILES})

target_link_libraries(${PROJECT_NAME} __DLL_NAME__)

set_target_properties(${PROJECT_NAME} PROPERTIES PREFIX "")
