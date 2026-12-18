"""统一错误码、异常与响应结构。

所有接口错误都通过 AuthError 抛出，由 Flask 全局处理器统一转换为标准 JSON。
"""
from enum import Enum
from typing import Optional, Any, Dict


class ErrorCode(str, Enum):
    INVALID_REQUEST = "INVALID_REQUEST"          # 请求体非 JSON / 结构错误
    MISSING_FIELD = "MISSING_FIELD"              # 必填字段缺失
    INVALID_ACCOUNT = "INVALID_ACCOUNT"          # 账号格式非法
    INVALID_PASSWORD = "INVALID_PASSWORD"        # 密码格式非法
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"  # 账号或密码错误
    ACCOUNT_LOCKED = "ACCOUNT_LOCKED"            # 失败次数过多被锁定
    ADAPTER_ERROR = "ADAPTER_ERROR"              # 学校认证系统不可用
    TOKEN_MISSING = "TOKEN_MISSING"              # 缺少令牌
    TOKEN_INVALID = "TOKEN_INVALID"              # 令牌不存在/格式错误
    TOKEN_EXPIRED = "TOKEN_EXPIRED"              # 令牌过期
    TOKEN_REVOKED = "TOKEN_REVOKED"              # 令牌已失效（登出）
    UNAUTHORIZED = "UNAUTHORIZED"                # 未认证
    FORBIDDEN = "FORBIDDEN"                      # 已认证但角色无权限
    NOT_FOUND = "NOT_FOUND"                      # 资源不存在
    METHOD_NOT_ALLOWED = "METHOD_NOT_ALLOWED"
    INTERNAL_ERROR = "INTERNAL_ERROR"            # 服务端内部错误


# 错误码 -> HTTP 状态
HTTP_STATUS: Dict[ErrorCode, int] = {
    ErrorCode.INVALID_REQUEST: 400,
    ErrorCode.MISSING_FIELD: 400,
    ErrorCode.INVALID_ACCOUNT: 400,
    ErrorCode.INVALID_PASSWORD: 400,
    ErrorCode.INVALID_CREDENTIALS: 401,
    ErrorCode.ACCOUNT_LOCKED: 429,
    ErrorCode.ADAPTER_ERROR: 502,
    ErrorCode.TOKEN_MISSING: 401,
    ErrorCode.TOKEN_INVALID: 401,
    ErrorCode.TOKEN_EXPIRED: 401,
    ErrorCode.TOKEN_REVOKED: 401,
    ErrorCode.UNAUTHORIZED: 401,
    ErrorCode.FORBIDDEN: 403,
    ErrorCode.NOT_FOUND: 404,
    ErrorCode.METHOD_NOT_ALLOWED: 405,
    ErrorCode.INTERNAL_ERROR: 500,
}

# 默认错误文案（不泄露内部细节）
DEFAULT_MESSAGES: Dict[ErrorCode, str] = {
    ErrorCode.INVALID_REQUEST: "请求格式错误，请提交 JSON 对象",
    ErrorCode.MISSING_FIELD: "缺少必填字段",
    ErrorCode.INVALID_ACCOUNT: "账号格式不合法",
    ErrorCode.INVALID_PASSWORD: "密码格式不合法",
    ErrorCode.INVALID_CREDENTIALS: "账号或密码错误",
    ErrorCode.ACCOUNT_LOCKED: "失败次数过多，账号临时锁定，请稍后再试",
    ErrorCode.ADAPTER_ERROR: "认证服务暂不可用，请稍后重试",
    ErrorCode.TOKEN_MISSING: "缺少访问令牌",
    ErrorCode.TOKEN_INVALID: "访问令牌无效",
    ErrorCode.TOKEN_EXPIRED: "访问令牌已过期，请重新登录",
    ErrorCode.TOKEN_REVOKED: "访问令牌已失效，请重新登录",
    ErrorCode.UNAUTHORIZED: "未认证，请先登录",
    ErrorCode.FORBIDDEN: "当前角色无权访问该功能",
    ErrorCode.NOT_FOUND: "请求的资源不存在",
    ErrorCode.METHOD_NOT_ALLOWED: "请求方法不被允许",
    ErrorCode.INTERNAL_ERROR: "服务内部错误",
}


class AuthError(Exception):
    """业务异常，携带错误码、HTTP 状态与可选明细。"""

    def __init__(
        self,
        code: ErrorCode,
        message: Optional[str] = None,
        details: Optional[Any] = None,
        http_status: Optional[int] = None,
    ):
        self.code = code
        self.message = message or DEFAULT_MESSAGES.get(code, "请求失败")
        self.details = details
        self.http_status = http_status or HTTP_STATUS.get(code, 400)
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        body: Dict[str, Any] = {
            "success": False,
            "error": {
                "code": self.code.value,
                "message": self.message,
            },
        }
        if self.details is not None:
            body["error"]["details"] = self.details
        return body


def ok(data: Any = None, message: str = "ok") -> Dict[str, Any]:
    """统一成功响应。"""
    body: Dict[str, Any] = {"success": True, "message": message}
    if data is not None:
        body["data"] = data
    return body
