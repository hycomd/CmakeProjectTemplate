/**
 * @file Test.cpp
 * @brief 调用 __DLL_NAME__.dll 导出函数的测试程序。
 *
 * 直接链接 DLL 导入库并调用导出函数；exe 与 dll 都输出到 ../run 目录。
 */
#include <iostream>
#include <cstdlib>
#include "__DLL_NAME__.h"

int main()
{
    std::wcout << L"Add(3, 4) = " << __NAMESPACE__::Add(3, 4) << std::endl;

    wchar_t buf[128] = { 0 };
    if (__NAMESPACE__::GetVersion(buf, 128) == 0)
    {
        std::wcout << L"Version = " << buf << std::endl;
    }

    system("pause");
    return 0;
}
