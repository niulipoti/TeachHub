"""认证适配层契约。

替换学校认证系统时，只需实现 AuthAdapter 的两个方法并注册即可；
业务层只依赖本抽象，不关心认证后端是数据库、LDAP、CAS 还是 HTTP 接口。
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Any, Optional


@dataclass
class AuthResult:
    """认证结果：只包含必要身份信息，绝不包含密码或凭据。"""
    success: bool
    user_id: str = ""
    staff_id: str = ""
    name: str = ""
    role: str = ""
    department: str = ""
    message: str = ""
    raw: Optional[Dict[str, Any]] = None  # 仅供适配层内部排错，业务层不落库

    def to_identity(self) -> Dict[str, Any]:
        """输出可落库的最小身份集合（白名单，防止密码混入）。"""
        return {
            "user_id": self.user_id,
            "staff_id": self.staff_id,
            "name": self.name,
            "role": self.role,
            "department": self.department,
        }


class AuthAdapter(ABC):
    """所有认证适配器的基类。"""

    @abstractmethod
    def authenticate(self, account: str, password: str) -> AuthResult:
        """校验账号密码，返回 AuthResult。禁止抛出异常到业务层之外。"""
        raise NotImplementedError

    def name(self) -> str:
        return self.__class__.__name__
