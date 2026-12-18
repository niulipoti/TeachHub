"""账号与密码输入校验。

校验只做格式/长度/字符白名单检查，不做语义判断（语义交给学校认证适配层）。
所有规则返回统一 AuthError，便于前端按错误码处理。
"""
import re
from typing import Any, Dict, Tuple

from errors import AuthError, ErrorCode

# 学校账号：4-32 位，字母开头，允许字母数字下划线与点、短横线（兼容工号/学号/邮箱前缀）
ACCOUNT_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_.\-]{3,31}$")
# 学号型纯数字账号（部分学校用学号登录）
ACCOUNT_NUMERIC_RE = re.compile(r"^\d{6,20}$")

MIN_PASSWORD_LEN = 8
MAX_PASSWORD_LEN = 128
MAX_ACCOUNT_LEN = 64


def validate_login_payload(payload: Any) -> Tuple[str, str]:
    """校验登录请求体，返回 (account, password)。"""
    if not isinstance(payload, dict):
        raise AuthError(ErrorCode.INVALID_REQUEST)

    for field in ("account", "password"):
        if field not in payload:
            raise AuthError(ErrorCode.MISSING_FIELD, f"缺少必填字段：{field}",
                            details={"field": field})

    account = payload.get("account")
    password = payload.get("password")

    if not isinstance(account, str):
        raise AuthError(ErrorCode.INVALID_ACCOUNT, "账号必须是字符串")
    account = account.strip()
    if not account:
        raise AuthError(ErrorCode.INVALID_ACCOUNT, "账号不能为空")
    if len(account) > MAX_ACCOUNT_LEN:
        raise AuthError(ErrorCode.INVALID_ACCOUNT, "账号长度超限")
    if not (ACCOUNT_RE.match(account) or ACCOUNT_NUMERIC_RE.match(account)):
        raise AuthError(ErrorCode.INVALID_ACCOUNT,
                        "账号需为 4-32 位字母开头的字母数字组合，或 6-20 位数字学号")

    if not isinstance(password, str):
        raise AuthError(ErrorCode.INVALID_PASSWORD, "密码必须是字符串")
    if len(password) < MIN_PASSWORD_LEN:
        raise AuthError(ErrorCode.INVALID_PASSWORD,
                        f"密码长度至少 {MIN_PASSWORD_LEN} 位")
    if len(password) > MAX_PASSWORD_LEN:
        raise AuthError(ErrorCode.INVALID_PASSWORD,
                        f"密码长度不能超过 {MAX_PASSWORD_LEN} 位")
    if "\x00" in password:
        raise AuthError(ErrorCode.INVALID_PASSWORD, "密码包含非法字符")

    return account, password


def validate_token_header(auth_header: str) -> str:
    """从 Authorization 请求头提取 Bearer 令牌。"""
    if not auth_header or not isinstance(auth_header, str):
        raise AuthError(ErrorCode.TOKEN_MISSING)
    parts = auth_header.strip().split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1].strip():
        raise AuthError(ErrorCode.TOKEN_INVALID,
                        "Authorization 头格式应为：Bearer <token>")
    return parts[1].strip()
