# 统一响应封装 —— 确保所有 API 返回格式一致

from typing import Any, Optional 

# ==================== 成功响应 ====================
def success_response(data: Any = None, message: str = "success", code: int = 200):
    """
    成功响应封装函数

    参数：
        data: 响应数据（任意类型）
        message: 提示信息，默认 "success"
        code: 业务状态码，默认 200

    返回格式：
        {"code": 200, "message": "success", "data": {...}}
    """
    return {"code": code, "message": message, "data": data}

# ==================== 错误响应 ====================
def error_response(message: str = "error", code: int = 400, data: Any = None):
    """
    错误响应封装函数

    参数：
        message: 错误信息
        code: 错误码，默认 400
        data: 附加数据（通常为 None）

    返回格式：
        {"code": 400, "message": "错误信息", "data": null}
    """
    return {"code": code, "message": message, "data": data}