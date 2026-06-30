/** @file __DLL_NAME__.h
* @brief  __DLL_NAME__ DLL 公共接口。
*/
#pragma once
#include "CommonHeader.h"
#include <string.h>

namespace __NAMESPACE__
{
	/** @brief 两整数相加。 */
	DLL_API int Add(int a, int b);

	/** @brief 取版本字符串写入 outBuf，成功返回 0，失败返回 -1。 */
	DLL_API int GetVersion(char* outBuf, int bufLen);
}
