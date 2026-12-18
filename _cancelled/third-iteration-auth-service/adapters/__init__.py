"""认证适配层包。

get_adapter() 根据 config.AUTH_ADAPTER 选择实现：
  mock   -> MockAuthAdapter（本地演示）
  school -> SchoolAuthAdapter（对接学校统一身份认证）
"""
import config
from .base import AuthAdapter, AuthResult
from .mock_adapter import MockAuthAdapter
from .school_adapter import SchoolAuthAdapter


def get_adapter() -> AuthAdapter:
    name = (config.AUTH_ADAPTER or "mock").lower()
    if name == "school":
        return SchoolAuthAdapter()
    return MockAuthAdapter()


__all__ = ["AuthAdapter", "AuthResult", "get_adapter", "MockAuthAdapter", "SchoolAuthAdapter"]
