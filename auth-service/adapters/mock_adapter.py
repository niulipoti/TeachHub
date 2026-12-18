"""演示认证适配器（仅用于本地开发/测试，禁止生产使用）。

密码以哈希形式内置，明文不落盘；演示账号来自虚构案例数据。
"""
import hashlib
from typing import Dict

from .base import AuthAdapter, AuthResult

# 演示账号：account -> (salted_hash, 身份信息)
# 密码明文仅用于生成下方哈希，正式环境应替换为学校系统。
def _h(password: str) -> str:
    return hashlib.sha256(("demo$" + password).encode("utf-8")).hexdigest()


_DEMO_USERS: Dict[str, Dict[str, str]] = {
    "T20250012": {
        "hash": _h(" Teach@2025 "), "user_id": "u-t-001", "staff_id": "T20250012",
        "name": "李老师", "role": "teacher", "department": "计算机学院",
    },
    "T20250013": {
        "hash": _h(" Teach@2025 "), "user_id": "u-a-001", "staff_id": "T20250013",
        "name": "王老师", "role": "academic_affairs", "department": "教务处",
    },
    "ADMIN001": {
        "hash": _h(" Admin@2025 "), "user_id": "u-adm-001", "staff_id": "ADMIN001",
        "name": "管理员", "role": "admin", "department": "信息中心",
    },
    "2025123456": {
        "hash": _h(" Stu@2025! "), "user_id": "u-s-001", "staff_id": "2025123456",
        "name": "某同学", "role": "student", "department": "计算机学院",
    },
}


class MockAuthAdapter(AuthAdapter):
    """内置演示账号的认证适配器。"""

    def authenticate(self, account: str, password: str) -> AuthResult:
        rec = _DEMO_USERS.get(account)
        if not rec or hashlib.sha256(("demo$" + password).encode("utf-8")).hexdigest() != rec["hash"]:
            return AuthResult(success=False, message="账号或密码错误")
        return AuthResult(
            success=True,
            user_id=rec["user_id"],
            staff_id=rec["staff_id"],
            name=rec["name"],
            role=rec["role"],
            department=rec["department"],
        )
