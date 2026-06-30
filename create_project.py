#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CMake C++ DLL 项目模板生成器
=================================================
基于典型 MinGW + Visual Studio CMake DLL 工程结构，生成一个可在 Visual Studio 中
用 "打开文件夹 (CMake)" 方式直接打开的 C++ 项目，包含一个 DLL 目标和一个 Test 可执行目标。

Test 通过导入库直接链接并调用 DLL 导出函数（不再使用 LoadLibrary 动态加载）。

支持两种字符版本：
    wchar —— 宽字符版 (DLL 接口使用 wchar_t*，启用 -DUNICODE -D_UNICODE)
    char  —— 窄字符版 (DLL 接口使用 char*，不启用 UNICODE)

Visual Studio / Ninja 路径会自动扫描 C 盘默认安装路径：
    仅检测到一个版本则自动选用；检测到多个版本则交互询问（默认最高版本）；
    也可用 --vs <年份> 直接指定，跳过交互。

用法示例:
    # 交互式默认参数已足够，最简用法：
    python create_project.py -n MyProject -d MyDll -f wchar

    # 指定输出目录、命名空间、只看不写 (dry-run)
    python create_project.py -n MyProject -d MyDll -f char --namespace biz -o D:\\proj --dry-run

    # 指定 VS 版本（跳过多版本交互）
    python create_project.py -n MyProject -d MyDll -f wchar --vs 2022
"""
import argparse
import re
import sys
from pathlib import Path

# 让 stdout/stderr 走 UTF-8，避免在 GBK 控制台下打印中文/特殊字符时崩溃
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

# --- 路径常量 ---------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
TEMPLATE_ROOT = SCRIPT_DIR / "_templates"
SHARED_DIR = TEMPLATE_ROOT / "_shared"
FLAVORS = ("wchar", "char")

# --- 内容/文件名占位 token --------------------------------------------------
TOKEN_PROJECT = "__PROJECT_NAME__"
TOKEN_DLL = "__DLL_NAME__"
TOKEN_NAMESPACE = "__NAMESPACE__"
TOKEN_NINJA = "__NINJA_PATH__"

# 合法 C/C++ 标识符（字母/下划线开头，后接字母/数字/下划线）
IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

# --- Visual Studio / Ninja 探测 ---------------------------------------------
# VS2022 是 64 位 IDE，默认装在 "Program Files"；VS2017/2019 装在 "Program Files (x86)"
_VS_SEARCH_ROOTS = (
    Path(r"C:\Program Files\Microsoft Visual Studio"),
    Path(r"C:\Program Files (x86)\Microsoft Visual Studio"),
)
# 同一年份下多个 edition 的优先级（数字越小越优先）
_VS_EDITION_RANK = {
    "Enterprise": 0, "Professional": 1, "Community": 2, "Preview": 3, "BuildTools": 4,
}
# 找不到任何 VS 时的兜底路径（原模板默认值）
_DEFAULT_NINJA = (
    Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community")
    / "Common7" / "IDE" / "CommonExtensions" / "Microsoft" / "CMake" / "Ninja" / "ninja.exe"
)


def validate_name(name: str, label: str) -> str:
    if not name:
        sys.exit(f"错误: {label} 不能为空")
    if not IDENT_RE.match(name):
        sys.exit(
            f"错误: {label} '{name}' 不是合法的 C/C++ 标识符\n"
            f"      仅允许 字母/数字/下划线，且首字符必须为字母或下划线。"
        )
    return name


def discover_vs_ninja():
    """扫描 C 盘默认安装路径，返回按 (版本降序, edition 优先级) 排序的候选列表。

    每项为 dict: {"year": int, "edition": str, "ninja": Path}。
    只收录真实存在 ninja.exe 的安装。
    """
    found = []
    for root in _VS_SEARCH_ROOTS:
        if not root.is_dir():
            continue
        for year_dir in root.iterdir():
            if not (year_dir.is_dir() and year_dir.name.isdigit()):
                continue
            year = int(year_dir.name)
            for edition_dir in year_dir.iterdir():
                if not edition_dir.is_dir():
                    continue
                ninja = (edition_dir / "Common7" / "IDE" / "CommonExtensions"
                         / "Microsoft" / "CMake" / "Ninja" / "ninja.exe")
                if ninja.is_file():
                    found.append({"year": year, "edition": edition_dir.name, "ninja": ninja})
    found.sort(key=lambda c: (-c["year"], _VS_EDITION_RANK.get(c["edition"], 9), str(c["ninja"])))
    return found


def pick_vs_ninja(prefer_year=None):
    """选择 ninja.exe 路径。

    - 无任何安装 -> 回退到默认 VS2022 路径并告警。
    - 仅一个版本 -> 自动选用。
    - 多个版本 -> 交互询问，默认最高版本；非交互 (stdin 非 tty) 取最高版本。
    - prefer_year 给定 -> 取该年份下优先级最高的 edition。
    """
    candidates = discover_vs_ninja()

    if not candidates:
        print("警告: 未在 C 盘默认路径下扫描到 Visual Studio 的 ninja.exe，"
              "回退到默认 VS2022 路径。如路径不符请手动改 src/CMakeSettings.json。")
        return _DEFAULT_NINJA

    # 按年份去重；candidates 已排序，每年取第一项（即最优 edition）
    best_per_year = {}
    for c in candidates:
        best_per_year.setdefault(c["year"], c)
    years_desc = sorted(best_per_year.keys(), reverse=True)

    if prefer_year is not None:
        if prefer_year not in best_per_year:
            sys.exit(f"错误: --vs {prefer_year} 未找到对应安装。"
                     f" 可用版本: {', '.join(map(str, years_desc))}")
        chosen = best_per_year[prefer_year]
        print(f"Visual Studio: VS{chosen['year']} {chosen['edition']}")
        return chosen["ninja"]

    if len(years_desc) == 1:
        chosen = best_per_year[years_desc[0]]
        print(f"Visual Studio: VS{chosen['year']} {chosen['edition']} (唯一检测到的版本)")
        return chosen["ninja"]

    # 多个版本
    if not sys.stdin.isatty():
        chosen = best_per_year[years_desc[0]]
        print(f"Visual Studio: VS{chosen['year']} {chosen['edition']} (非交互模式，自动取最高版本)")
        return chosen["ninja"]

    print("检测到多个 Visual Studio 版本：")
    options = [best_per_year[y] for y in years_desc]
    for i, c in enumerate(options):
        suffix = "  (默认)" if i == 0 else ""
        print(f"  [{i + 1}] VS{c['year']} {c['edition']}{suffix}")
    while True:
        try:
            raw = input(f"请选择 [1-{len(options)}]，回车默认 1: ").strip()
        except EOFError:
            raw = ""
        if raw == "":
            idx = 0
            break
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            idx = int(raw) - 1
            break
        print("输入无效，请重试。")
    chosen = options[idx]
    print(f"已选择: VS{chosen['year']} {chosen['edition']}")
    return chosen["ninja"]


def transform_segment(segment: str, replacements: dict) -> str:
    """对单个路径片段做 token 替换，并处理 dot.xxx -> .xxx 的 dotfile 规则。"""
    for tok, val in replacements.items():
        segment = segment.replace(tok, val)
    # 'dot.gitignore' -> '.gitignore' ；'dot.gitkeep' -> '.gitkeep'
    if segment.startswith("dot."):
        segment = segment[3:]  # 去掉 "dot"，保留 "."
    return segment


def collect_files(src_root: Path, out_root: Path, replacements: dict):
    """递归遍历某个模板根目录，返回 [(out_path, content), ...]。"""
    result = []
    if not src_root.exists():
        return result
    for path in sorted(src_root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(src_root)
        new_parts = [transform_segment(part, replacements) for part in rel.parts]
        out_path = out_root.joinpath(*new_parts)
        content = path.read_text(encoding="utf-8")
        for tok, val in replacements.items():
            content = content.replace(tok, val)
        result.append((out_path, content))
    return result


def main():
    ap = argparse.ArgumentParser(
        description="生成 CMake C++ DLL 项目模板 (支持 wchar/char 两版)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("-n", "--name", required=True, help="项目名称，如 MyProject (生成顶层目录名与 project())")
    ap.add_argument("-d", "--dll", required=True, help="DLL 名称，如 MyDll (生成 src/MyDll/ 目录与 .dll/.cpp/.h)")
    ap.add_argument("-f", "--flavor", choices=FLAVORS, default="wchar",
                    help="字符版本: wchar(宽字符, 默认) 或 char(窄字符)")
    ap.add_argument("--namespace", default=None,
                    help="C++ 命名空间名 (默认与 DLL 名称相同)")
    ap.add_argument("-o", "--out", default=None,
                    help="输出根目录 (默认: 脚本父目录下的 <项目名称>/)")
    ap.add_argument("--vs", type=int, default=None, metavar="YEAR",
                    help="指定 Visual Studio 版本年份 (如 2019/2022)，跳过交互询问；"
                         "不指定时自动扫描，多版本则交互选择")
    ap.add_argument("--dry-run", action="store_true",
                    help="只打印将要生成的文件清单，不实际写盘")
    args = ap.parse_args()

    proj = validate_name(args.name, "项目名称 --name/-n")
    dll = validate_name(args.dll, "DLL 名称 --dll/-d")
    ns = validate_name(args.namespace or dll, "命名空间 --namespace")
    flavor = args.flavor

    flavor_dir = TEMPLATE_ROOT / flavor
    if not flavor_dir.exists():
        sys.exit(f"错误: 找不到模板目录 {flavor_dir}")

    out_root = (Path(args.out).resolve()
                if args.out
                else (SCRIPT_DIR.parent / proj).resolve())

    # 探测 Visual Studio / Ninja 路径（多版本交互）
    ninja_path = pick_vs_ninja(prefer_year=args.vs)

    replacements = {
        TOKEN_PROJECT: proj,
        TOKEN_DLL: dll,
        TOKEN_NAMESPACE: ns,
        TOKEN_NINJA: ninja_path.as_posix(),
    }

    # 先 _shared，后 flavor；同名文件 flavor 覆盖 _shared（用 dict 自然去重/覆盖）
    files = {}
    for root in (SHARED_DIR, flavor_dir):
        for p, c in collect_files(root, out_root, replacements):
            files[p] = c

    # --- 打印清单 -----------------------------------------------------------
    print("=" * 64)
    print(f"  字符版本 : {flavor}")
    print(f"  项目名称 : {proj}")
    print(f"  DLL  名称: {dll}")
    print(f"  命名空间 : {ns}")
    print(f"  Ninja   : {ninja_path.as_posix()}")
    print(f"  输出目录 : {out_root}")
    print(f"  文件数量 : {len(files)}")
    print("-" * 64)
    for p in sorted(files):
        try:
            rel = p.relative_to(out_root).as_posix()
        except ValueError:
            rel = str(p)
        print(f"    {rel}")
    print("=" * 64)

    if args.dry_run:
        print("(dry-run 模式，未实际写入磁盘)")
        return 0

    # --- 安全检查 -----------------------------------------------------------
    if out_root.exists() and any(out_root.iterdir()):
        sys.exit(f"错误: 输出目录已存在且非空，为避免覆盖已中止: {out_root}\n"
                 f"      请换一个目录，或先删除/清空该目录。")

    # --- 写盘 ---------------------------------------------------------------
    for p, c in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(c, encoding="utf-8", newline="\n")

    print("生成完成 [OK]")
    print()
    print("在 Visual Studio 中打开：")
    print(f"    File -> Open -> CMake...  选择文件夹:  {out_root / 'src'}")
    print(f"    （或直接打开 {out_root / 'src' / 'CMakeLists.txt'}）")
    print()
    print("编译产物输出位置：")
    print(f"    DLL/EXE -> {out_root / 'run'}")
    print(f"    导入库  -> {out_root / 'Lib'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
