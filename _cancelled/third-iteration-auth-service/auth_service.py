"""认证核心服务：登录、令牌校验、失效、权限与审计。

设计要点：
  - 密码只传给适配层，认证成功后立即丢弃，不进入任何存储。
  - 令牌用 secrets.token_urlsafe 生成，仅以 SHA-256 哈希落库。
  - 令牌状态：有效 / 过期 / 已撤销（登出），校验时逐一判定。
  - 身份按白名单落库（user_id/staff_id/name/role/department），输出脱敏。
"""
import secrets
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Tuple

import config
import store
from adapters import get_adapter
from errors import AuthError, ErrorCode


# 账号 -> (失败次数, 窗口起始时间) 的进程内计数（生产环境应换 Redis）
_failed_attempts: Dict[str, Tuple[int, float]] = {}


def _mask_staff_id(staff_id: str) -> str:
    """教工号/学号脱敏：保留前2后2，中间打码。"""
    if len(staff_id) <= 4:
        return staff_id[:1] + "*" * (len(staff_id) - 1)
    return staff_id[:2] + "*" * (len(staff_id) - 4) + staff_id[-2:]


def _mask_ip(ip: str) -> str:
    if not ip:
        return ""
    parts = ip.split(".")
    if len(parts) == 4:
        return f"{parts[0]}.{parts[1]}.*.*"
    return ip.split(":")[0] + ":*"


def _check_lock(account: str) -> None:
    cnt, start = _failed_attempts.get(account, (0, 0.0))
    if cnt >= config.MAX_FAILED_ATTEMPTS and (time.time() - start) < config.FAILED_WINDOW_SECONDS:
        raise AuthError(ErrorCode.ACCOUNT_LOCKED)


def _record_failure(account: str) -> None:
    cnt, start = _failed_attempts.get(account, (0, time.time()))
    if time.time() - start > config.FAILED_WINDOW_SECONDS:
        cnt, start = 0, time.time()
    _failed_attempts[account] = (cnt + 1, start)


def _clear_failure(account: str) -> None:
    _failed_attempts.pop(account, None)


def login(account: str, password: str, ip: str = "", user_agent: str = "") -> Dict[str, Any]:
    """登录：认证 -> 身份落库 -> 创建令牌 -> 审计。返回令牌与权限。"""
    _check_lock(account)

    adapter = get_adapter()
    try:
        result = adapter.authenticate(account, password)
    except Exception:
        # 适配层异常统一降级，不暴露内部细节
        store.append_audit({"event": "AUTH_ADAPTER_ERROR", "account": account, "ip": _mask_ip(ip)})
        raise AuthError(ErrorCode.ADAPTER_ERROR)

    if not result.success:
        _record_failure(account)
        store.append_audit({
            "event": "LOGIN_FAILED", "account": account,
            "ip": _mask_ip(ip), "reason": "invalid_credentials",
        })
        raise AuthError(ErrorCode.INVALID_CREDENTIALS)

    # role 必须是在册角色，否则视为无权限访客
    if result.role not in config.ROLE_PERMISSIONS:
        result.role = "guest"

    # 身份白名单落库（不含密码）
    store.upsert_user(result.to_identity())

    # 创建令牌：明文只在内存返回，落库仅哈希
    token = secrets.token_urlsafe(32)
    expires_at = (datetime.now(timezone.utc) + timedelta(seconds=config.TOKEN_TTL_SECONDS)).isoformat()
    store.create_session(token, result.user_id, result.role, expires_at, _mask_ip(ip))

    permissions = sorted(config.ROLE_PERMISSIONS.get(result.role, set()))
    _clear_failure(account)
    store.append_audit({
        "event": "LOGIN_SUCCESS",
        "account": account,
        "user_id": result.user_id,
        "staff_id_masked": _mask_staff_id(result.staff_id),
        "role": result.role,
        "ip": _mask_ip(ip),
        "permissions": permissions,
    })

    return {
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": config.TOKEN_TTL_SECONDS,
        "expires_at": expires_at,
        "user": {
            "user_id": result.user_id,
            "staff_id_masked": _mask_staff_id(result.staff_id),
            "name": result.name,
            "role": result.role,
            "role_label": config.ROLE_LABELS.get(result.role, result.role),
            "department": result.department,
        },
        "permissions": permissions,
    }


def _get_valid_session(token: str) -> Dict[str, Any]:
    """校验令牌并返回会话，失效则抛标准错误。"""
    session = store.get_session(token)
    if not session:
        raise AuthError(ErrorCode.TOKEN_INVALID)
    if session["revoked"]:
        raise AuthError(ErrorCode.TOKEN_REVOKED)
    try:
        exp = datetime.fromisoformat(session["expires_at"])
    except ValueError:
        raise AuthError(ErrorCode.TOKEN_INVALID)
    if exp <= datetime.now(timezone.utc):
        raise AuthError(ErrorCode.TOKEN_EXPIRED)
    store.touch_session(token)
    return session


def verify(token: str) -> Dict[str, Any]:
    """供智能体调用：校验令牌有效性，返回身份与权限，不刷新令牌。"""
    session = _get_valid_session(token)
    user = store.get_user(session["user_id"]) or {}
    role = session["role"]
    store.append_audit({
        "event": "TOKEN_VERIFIED", "user_id": session["user_id"], "role": role,
    })
    return {
        "valid": True,
        "user": {
            "user_id": session["user_id"],
            "staff_id_masked": _mask_staff_id(user.get("staff_id", "")),
            "name": user.get("name", ""),
            "role": role,
            "role_label": config.ROLE_LABELS.get(role, role),
            "department": user.get("department", ""),
        },
        "permissions": sorted(config.ROLE_PERMISSIONS.get(role, set())),
        "expires_at": session["expires_at"],
    }


def logout(token: str) -> Dict[str, Any]:
    """登出：撤销令牌，之后所有携带该令牌的请求都被拦截。"""
    session = store.get_session(token)
    if not session:
        raise AuthError(ErrorCode.TOKEN_INVALID)
    if not session["revoked"]:
        store.revoke_session(token)
    store.append_audit({"event": "LOGOUT", "user_id": session["user_id"]})
    return {"revoked": True}


def require_permission(token: str, feature: str) -> Dict[str, Any]:
    """功能访问前置拦截：未认证 -> 401；角色无权限 -> 403；功能被开关关闭 -> 403。"""
    session = _get_valid_session(token)
    role = session["role"]
    allowed = config.ROLE_PERMISSIONS.get(role, set())
    if feature not in allowed:
        store.append_audit({
            "event": "ACCESS_DENIED", "user_id": session["user_id"],
            "role": role, "feature": feature, "reason": "forbidden",
        })
        raise AuthError(ErrorCode.FORBIDDEN,
                        f"角色 {config.ROLE_LABELS.get(role, role)} 无权使用 {feature}（{config.FEATURES.get(feature, '')}）")
    # CR-05：邮件授权代发默认关闭，阶段 1 只允许草稿/复制
    if feature == "F20" and not config.MAIL_SEND_ENABLED:
        store.append_audit({
            "event": "ACCESS_DENIED", "user_id": session["user_id"],
            "role": role, "feature": feature, "reason": "feature_disabled",
        })
        raise AuthError(ErrorCode.FORBIDDEN,
                        "F20 通知邮件授权代发默认关闭（AUTH_MAIL_SEND_ENABLED=0）；阶段 1 请使用通知草稿/复制（F6）")
    store.append_audit({
        "event": "ACCESS_GRANTED", "user_id": session["user_id"],
        "role": role, "feature": feature,
    })
    return {"user_id": session["user_id"], "role": role, "feature": feature}
