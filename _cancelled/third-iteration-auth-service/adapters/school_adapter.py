"""学校认证系统 HTTP 适配器模板（对接真实统一身份认证）。

通过环境变量配置：
  SCHOOL_AUTH_URL      认证接口地址（必须 HTTPS）
  SCHOOL_AUTH_TIMEOUT  超时秒数，默认 5
  SCHOOL_AUTH_TOKEN    可选的网关密钥（放在 Header，非用户密码）

约定学校接口：POST JSON {account, password} -> {code, data:{...}}
业务适配器负责把学校返回映射为 AuthResult；响应中的密码/凭据字段一律丢弃。
"""
import os
from typing import Any, Dict

import requests

from .base import AuthAdapter, AuthResult

# 学校返回中被视为敏感、必须丢弃的字段（绝不进入 AuthResult/落库）
_SENSITIVE_KEYS = {"password", "passwd", "pwd", "token", "access_token",
                   "refresh_token", "credential", "secret", "session_id"}


class SchoolAuthAdapter(AuthAdapter):
    """对接学校统一身份认证的 HTTP 适配器。"""

    def __init__(self) -> None:
        self.url = os.getenv("SCHOOL_AUTH_URL", "")
        self.timeout = float(os.getenv("SCHOOL_AUTH_TIMEOUT", "5"))
        self.gateway_token = os.getenv("SCHOOL_AUTH_TOKEN", "")

    def authenticate(self, account: str, password: str) -> AuthResult:
        if not self.url:
            return AuthResult(success=False, message="学校认证接口未配置")
        headers: Dict[str, str] = {"Content-Type": "application/json"}
        if self.gateway_token:
            headers["Authorization"] = f"Bearer {self.gateway_token}"
        try:
            resp = requests.post(
                self.url,
                json={"account": account, "password": password},
                headers=headers,
                timeout=self.timeout,
            )
        except requests.RequestException:
            return AuthResult(success=False, message="认证服务连接失败")

        if resp.status_code != 200:
            return AuthResult(success=False, message="认证服务返回异常")

        try:
            payload: Dict[str, Any] = resp.json()
        except ValueError:
            return AuthResult(success=False, message="认证服务返回格式错误")

        # 只认成功码，且验证失败的响应不返回任何身份信息
        if str(payload.get("code")) != "0":
            return AuthResult(success=False, message="账号或密码错误")

        data = payload.get("data") or {}
        safe = {k: v for k, v in data.items() if k.lower() not in _SENSITIVE_KEYS}
        role = str(safe.get("role", "guest"))
        return AuthResult(
            success=True,
            user_id=str(safe.get("user_id", "")),
            staff_id=str(safe.get("staff_id", "")),
            name=str(safe.get("name", "")),
            role=role,
            department=str(safe.get("department", "")),
            raw=safe,
        )
