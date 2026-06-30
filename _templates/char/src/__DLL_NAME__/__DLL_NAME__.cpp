/** @file __DLL_NAME__.cpp
* @brief  __DLL_NAME__ DLL 实现。
*/
#include "__DLL_NAME__.h"
#include <string.h>

namespace __NAMESPACE__
{
	int Add(int a, int b)
	{
		return a + b;
	}

	int GetVersion(char* outBuf, int bufLen)
	{
		if (outBuf == nullptr || bufLen <= 0)
			return -1;

		const char* kVersion = "__DLL_NAME__ v1.0.0";
		strncpy(outBuf, kVersion, bufLen - 1);
		outBuf[bufLen - 1] = '\0';
		return 0;
	}
}
