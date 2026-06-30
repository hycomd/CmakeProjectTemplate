# CMake C++ DLL 项目模板生成器

基于典型 MinGW + Visual Studio CMake DLL 工程结构，一键生成一个可在 **Visual Studio** 中用
"打开文件夹 (CMake)" 方式直接打开的 C++ 项目，内含 **一个 DLL 目标 + 一个 Test 可执行目标**。

Test 通过导入库**直接链接并调用** DLL 的导出函数（不再使用 `LoadLibrary` 动态加载）。

支持两种字符版本：

| 版本 | DLL 接口 | Unicode 宏 | 控制台输出 |
|------|----------|------------|-----------|
| `wchar` | `wchar_t*` | `-DUNICODE -D_UNICODE` | `std::wcout` |
| `char`  | `char*`   | （不启用）            | `std::cout`  |

---

## 1. 环境要求

模板 `CMakeSettings.json` 沿用参考工程的工具链配置，需满足：

- **MinGW-w64 GCC**：位于 `C:/MinGW/mingw64`（含 `bin/g++.exe`、`TOOLSET_VERSION=11.2.0`）
- **Visual Studio**（任意版本，Community 即可），使用其自带的 **Ninja**

> **VS 版本自动探测**：生成时脚本会扫描 C 盘默认安装路径
> （`C:\Program Files\Microsoft Visual Studio` 与 `C:\Program Files (x86)\Microsoft Visual Studio`
> 下的 `<年份>\<版本>\...\CMake\Ninja\ninja.exe`）。
>
> - 仅检测到一个版本 → 自动选用
> - 检测到多个版本 → 交互询问（默认最高版本）
> - 可用 `--vs <年份>` 直接指定，跳过交互
> - 一个都没找到 → 回退到默认 VS2022 Community 路径并告警，届时手动改 `src/CMakeSettings.json` 即可

## 2. 目录结构（本工具包自身）

```
CmakeProjectTemplate\
├── create_project.py            # 生成器主程序
├── README.md
└── _templates\
    ├── _shared\                 # 两版通用的文件（生成时先复制）
    │   ├── dot.gitignore        # → .gitignore
    │   ├── dot.gitattributes    # → .gitattributes
    │   ├── Include\CommonHeader.h
    │   ├── src\CMakeLists.txt
    │   ├── src\CMakeSettings.json   # 含 __NINJA_PATH__ 占位，生成时替换
    │   ├── run\dot.gitkeep      # 占位，保证 run/ 目录存在
    │   └── Lib\dot.gitkeep      # 占位，保证 Lib/ 目录存在
    ├── wchar\                   # 宽字符版特有文件
    │   ├── Include\__DLL_NAME__.h
    │   └── src\__DLL_NAME__\{CMakeLists.txt, __DLL_NAME__.cpp}
    │       └── Test\{CMakeLists.txt, Test.cpp}
    └── char\                    # 窄字符版特有文件（结构同 wchar）
```

**命名约定**：
- 文件名/目录名中的 `__DLL_NAME__` → 替换为传入的 DLL 名称
- 文件内容中的 `__PROJECT_NAME__` / `__DLL_NAME__` / `__NAMESPACE__` / `__NINJA_PATH__` → 同步替换
- 以 `dot.` 开头的文件名 → 生成时去掉 `dot` 变成点号开头（`dot.gitignore` → `.gitignore`）

## 3. 用法

```bash
# 最简：生成宽字符版，输出到 ../MyProject/
python create_project.py -n MyProject -d MyDll -f wchar

# 窄字符版，自定义命名空间与输出目录
python create_project.py -n MyProject -d MyDll -f char --namespace biz -o D:\work\MyProject

# 指定 VS 版本（机器上装了多个版本时跳过交互）
python create_project.py -n MyProject -d MyDll -f wchar --vs 2022

# 只看将生成哪些文件，不实际写盘
python create_project.py -n MyProject -d MyDll -f wchar --dry-run
```

参数说明：

| 参数 | 说明 |
|------|------|
| `-n, --name` | **必填**，项目名称（顶层目录名 + CMake `project()`） |
| `-d, --dll`  | **必填**，DLL 名称（`src/<dll>/` 目录名 + `.dll/.cpp/.h`） |
| `-f, --flavor` | `wchar`（默认）或 `char` |
| `--namespace` | C++ 命名空间名，默认同 DLL 名称 |
| `--vs` | 指定 VS 版本年份（如 `2022`），跳过多版本交互；不指定时自动扫描/询问 |
| `-o, --out`  | 输出根目录，默认 `../<项目名>/` |
| `--dry-run`  | 仅打印清单，不写盘 |

> 名称需为合法 C/C++ 标识符（字母/下划线开头，仅含字母数字下划线）。

## 4. 生成的项目结构

以 `-n MyProject -d MyDll -f wchar` 为例：

```
MyProject\
├── .gitignore
├── .gitattributes
├── Include\                # 对外头文件
│   ├── CommonHeader.h      # DLL 导入/导出宏（按 BUILDING_DLL 自动切换 dllexport/dllimport）
│   └── MyDll.h             # DLL 公共接口
├── Lib\                    # 导入库(.dll.a)输出目录
├── run\                    # .dll / .exe 输出目录
└── src\
    ├── CMakeLists.txt      # 根 CMake（设置输出路径、添加两个子目录）
    ├── CMakeSettings.json  # VS CMake 配置 (MinGW64 + Ninja)
    ├── MyDll\              # DLL 目标
    │   ├── CMakeLists.txt
    │   └── MyDll.cpp       # 可在此新建 include/ 与实现子目录，CMake 会递归扫描
    └── Test\               # 可执行目标（直接链接上面的 DLL）
        ├── CMakeLists.txt
        └── Test.cpp
```

## 5. 在 Visual Studio 中打开

1. 启动 VS → **文件 → 打开 → CMake...**
2. 选择生成项目的 **`src` 文件夹**（即 `MyProject\src`，其中含 `CMakeLists.txt` 与 `CMakeSettings.json`）
3. VS 会自动按 `CMakeSettings.json` 里的 `Mingw64-Debug` 配置进行 CMake 配置
4. 生成 → 产物落在 `MyProject\run\`（`MyDll.dll` + `Test.exe`），导入库落在 `MyProject\Lib\`
5. 在 `run\` 下运行 `Test.exe`，它通过导入库直接调用 `MyDll.dll` 的 `Add` / `GetVersion`

> 注意：`Test` 通过导入库链接 DLL，两个产物必须位于同一目录（默认都在 `run\`），
> Windows 加载器在 exe 所在目录找到 `MyDll.dll` 即可加载。

## 6. DLL 源码自动扫描

DLL 目标的 `CMakeLists.txt` 使用 `file(GLOB_RECURSE ... CONFIGURE_DEPENDS)` 递归扫描：

```cmake
include_directories(${PROJECT_SOURCE_DIR}/MyDll/include)   # 内部头文件目录

file(GLOB_RECURSE SRC_FILES CONFIGURE_DEPENDS
    "${PROJECT_SOURCE_DIR}/MyDll/*.cpp"
    "${PROJECT_SOURCE_DIR}/MyDll/*.hpp"
    "${PROJECT_SOURCE_DIR}/MyDll/*.h"
    "${PROJECT_SOURCE_DIR}/MyDll/*.c"
)
```

因此你可以在 `src/MyDll/` 下任意新建 **内部 `include/` 目录**与**实现子目录**，
其中的 `.cpp/.hpp/.h/.c` 会被自动收录、内部头文件会进入搜索路径，无需改动 CMake。
（`CONFIGURE_DEPENDS` 会在新增/删除文件后自动触发重新配置。）

## 7. 模板里的 DLL 示例（最小 stub）

为方便你往里填业务代码，DLL 仅含两个示例导出函数：

```cpp
namespace MyDll
{
    int Add(int a, int b);                       // 纯数值，两版一致
    int GetVersion(wchar_t* buf, int len);       // wchar 版：wchar_t*
    int GetVersion(char* buf,    int len);       // char  版：char*
}
```

把 `Add` / `GetVersion` 删掉、换成你的真实接口即可；新增的 `.cpp/.hpp/.h/.c` 文件放进
`src/<DLL>/`（含任意子目录）会被 `GLOB_RECURSE` 自动收录，无需改动 CMake。
