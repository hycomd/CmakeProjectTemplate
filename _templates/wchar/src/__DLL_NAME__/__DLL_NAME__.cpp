/** @file __DLL_NAME__.cpp
* @brief  __DLL_NAME__ DLL 实现。
*/
#include "__DLL_NAME__.h"
#include <wchar.h>

namespace __NAMESPACE__
{
	int Add(int a, int b)
	{
		return a + b;
	}

	int GetVersion(wchar_t* outBuf, int bufLen)
	{
		if (outBuf == nullptr || bufLen <= 0)
			return -1;

		const wchar_t* kVersion = L"__DLL_NAME__ v1.0.0";
		wcsncpy(outBuf, kVersion, bufLen - 1);
		outBuf[bufLen - 1] = L'\0';
		return 0;
	}
}
