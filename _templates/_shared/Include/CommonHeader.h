/** @file CommonHeader.h
* @brief  DLL 导入/导出宏定义（跨 GCC/MSVC）。
* @details
*   - DLL_API : extern "C" 接口；编译 DLL 目标时 (定义 BUILDING_DLL) 为 dllexport，
*               调用方包含头文件时为 dllimport
*   - DLL_PUBLIC / DLL_LOCAL : 跨平台可见性宏（GCC 用 visibility，MSVC 用 dllexport/dllimport）
*/
#pragma once

// extern "C" 接口导出/导入（编译 DLL 目标时 BUILDING_DLL -> dllexport，否则 -> dllimport）
#ifdef BUILDING_DLL
  #define DLL_API extern "C" __declspec(dllexport)
#else
  #define DLL_API extern "C" __declspec(dllimport)
#endif

// 符号/类可见性（跨平台）
#if defined(_WIN32) || defined(__CYGWIN__)
  #ifdef BUILDING_DLL
    #ifdef __GNUC__
      #define DLL_PUBLIC __attribute__((dllexport))
    #else
      #define DLL_PUBLIC __declspec(dllexport)
    #endif
  #else
    #ifdef __GNUC__
      #define DLL_PUBLIC __attribute__((dllimport))
    #else
      #define DLL_PUBLIC __declspec(dllimport)
    #endif
  #endif
  #define DLL_LOCAL
#else
  #if __GNUC__ >= 4
    #define DLL_PUBLIC __attribute__((visibility("default")))
    #define DLL_LOCAL  __attribute__((visibility("hidden")))
  #else
    #define DLL_PUBLIC
    #define DLL_LOCAL
  #endif
#endif
