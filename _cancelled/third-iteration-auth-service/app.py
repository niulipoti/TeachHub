"""认证服务 HTTP 接口（Flask），监听 localhost:8080。

统一约定：
  - 成功响应：{"success": true, "message": "...", "data": {...}}
  - 失败响应：{"success": false, "error": {"code": "...", "message": "..."}}
  - 除 /health 外，所有接口都需要 Bearer 令牌（登录接口除外）
"""
from functools import wraps
from typing import Any, Callable

from flask import Flask, request, jsonify

import auth_service
import config
import store
import validation
from errors import AuthError, ErrorCode, ok

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False


# ---------- 统一错误处理 ----------
@app.errorhandler(AuthError)
def handle_auth_error(exc: AuthError):
    response = app.response_class(
        response=__import__("json").dumps(exc.to_dict(), ensure_ascii=False),
        status=exc.http_status,
        mimetype="application/json",
    )
    return response


@app.errorhandler(404)
def handle_404(_):
    return AuthError(ErrorCode.NOT_FOUND).to_dict(), 404


@app.errorhandler(405)
def handle_405(_):
    return AuthError(ErrorCode.METHOD_NOT_ALLOWED).to_dict(), 405


@app.errorhandler(Exception)
def handle_unexpected(e):
    # 兜底：任何未捕获异常统一为 500，不泄露堆栈
    return AuthError(ErrorCode.INTERNAL_ERROR).to_dict(), 500


# ---------- 权限拦截装饰器 -------------------------------------------
def require_auth(feature: str = None):
    """认证 + 权限拦截装饰器。

    - 未携带/无效令牌 -> 401
    - feature 不为空且角色无该权限 -> 403
    """

    def decorator(fn):
        from functools import wraps as _wraps

        @_wraps(fn)
        def wrapper(*args, **kwargs):
            token = validation.validate_token_header(
                request.headers.get("Authorization", "")
            )
            if feature:
                ctx = auth_service.require_permission(token, feature)
            else:
                ctx = auth_service.verify(token)
            return fn(ctx, *args, **kwargs)

        return wrapper

    return decorator


def _client_ip() -> str:
    return request.headers.get("X-Forwarded-For", request.remote_addr or "").split(",")[0].strip()


# ---------- 接口 ----------
@app.get("/health")
def health():
    """健康检查（无需认证）。"""
    return jsonify(ok({"status": "up", "adapter": config.AUTH_ADAPTER}))


@app.post("/api/v1/auth/login")
def login():
    """登录：{account, password} -> 令牌 + 身份 + 权限。"""
    payload = request.get_json(silent=True)
    account, password = validation.validate_login_payload(payload)
    data = auth_service.login(account, password, ip=_client_ip(),
                              user_agent=request.headers.get("User-Agent", ""))
    return jsonify(ok(data, "登录成功"))


@app.post("/api/v1/auth/logout")
def logout():
    """登出：撤销当前令牌。需 Bearer 令牌。"""
    token = validation.validate_token_header(request.headers.get("Authorization"))
    auth_service.logout(token)
    return jsonify(ok({"revoked": True}, "已登出"))


@app.get("/api/v1/auth/verify")
def verify():
    """令牌校验（供智能体调用）。需 Bearer 令牌。"""
    token = validation.validate_token_header(request.headers.get("Authorization"))
    return jsonify(ok(auth_service.verify(token), "令牌有效"))


@app.get("/api/v1/auth/me")
def me():
    """当前身份与权限。需 Bearer 令牌。"""
    token = validation.validate_token_header(request.headers.get("Authorization"))
    data = auth_service.verify(token)
    return jsonify(ok({"user": data["user"], "permissions": data["permissions"]}))


@app.get("/api/v1/features")
@require_auth()
def features(ctx):
    """当前角色可用的功能清单。需 Bearer 令牌。"""
    perms = set(ctx["permissions"])
    items = [
        {"code": code, "name": name, "allowed": code in perms}
        for code, name in config.FEATURES.items()
    ]
    return jsonify(ok({"features": items}))


@app.post("/api/v1/features/<feature>/invoke")
def invoke_feature(feature):
    """智能体功能统一入口：按 feature（F1-F6）做权限拦截。

    未认证 -> 401；令牌失效 -> 401；角色无权限 -> 403。
    通过拦截后返回可调用确认，实际业务由各技能执行。
    """
    if feature not in config.FEATURES:
        raise AuthError(ErrorCode.NOT_FOUND, "功能不存在")
    token = validation.validate_token_header(request.headers.get("Authorization", ""))
    ctx = auth_service.require_permission(token, feature)
    payload = request.get_json(silent=True) or {}
    return jsonify(ok({
        "authorized": True,
        "feature": feature,
        "feature_name": config.FEATURES[feature],
        "user_id": ctx["user_id"],
        "role": ctx["role"],
        "hint": "权限校验通过，本次调用已记入审计；业务执行由对应智能体技能完成",
        "accepted_params": list(payload.keys()),
    }, "已授权"))


@app.get("/api/v1/audit/schema")
def audit_schema():
    """存储结构自检：证明数据库不含密码字段。无需认证（演示用）。"""
    return jsonify(ok(store.schema_snapshot()))


if __name__ == "__main__":
    store.init_db()
    app.run(host=config.HOST, port=config.PORT, debug=False, threaded=True)
