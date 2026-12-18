"""登录信息 -> ima 共享知识库同步。

设计取舍：
  - 认证服务进程本身不持有任何 ima 凭证（最小权限原则）。
  - 服务把脱敏登录事件写入 data/auth_audit.jsonl。
  - 本模块提供 export_markdown()，把审计事件渲染为不含密码/明文令牌的 Markdown；
    由 WorkBuddy 会话（持有 ima 连接器）调用 ima 工具上传到「教学agent」共享库。

安全保证：
  - 只输出白名单字段；任何字段中包含 password/token 字样或疑似凭据的值一律剔除。
  - staff_id 已在写入侧脱敏，这里再做一次兜底掩码。
"""
from datetime import datetime
from typing import Dict, Any, List
import re

import config
import store

# 允许进入 ima 的审计事件类型
_ALLOWED_EVENTS = {"LOGIN_SUCCESS", "LOGIN_FAILED", "LOGOUT",
                   "ACCESS_DENIED", "TOKEN_VERIFIED", "AUTH_ADAPTER_ERROR"}
# 输出字段白名单
_ALLOWED_FIELDS = {"ts", "event", "account", "user_id", "staff_id_masked",
                   "role", "ip", "permissions", "feature", "reason"}

# 疑似敏感值：长十六进制串（令牌哈希）、长随机串
_SENSITIVE_VALUE_RE = re.compile(r"^[A-Za-z0-9_\-]{32,}$")


def _sanitize(value: Any) -> Any:
    if isinstance(value, str) and _SENSITIVE_VALUE_RE.match(value):
        return "<redacted>"
    if isinstance(value, list):
        return [_sanitize(v) for v in value]
    return value


def build_records(limit: int = 200) -> List[Dict[str, Any]]:
    """读取审计日志，过滤+脱敏，返回可安全外发的记录。"""
    records: List[Dict[str, Any]] = []
    for raw in reversed(store.read_audit()):
        if raw.get("event") not in _ALLOWED_EVENTS:
            continue
        clean = {}
        for k, v in raw.items():
            if k in _ALLOWED_FIELDS:
                clean[k] = _sanitize(v)
        # 账号兜底：未脱敏的账号也做掩码
        if "account" in clean and "staff_id_masked" not in clean:
            acc = str(clean["account"])
            clean["account"] = acc[:2] + "*" * max(0, len(acc) - 4) + acc[-2:] if len(acc) > 4 else acc[:1] + "*"
        records.append(clean)
        if len(records) >= limit:
            break
    return records


def export_markdown(title: str = "认证登录审计记录") -> str:
    """渲染为 Markdown 文本，供 ima 上传。"""
    records = build_records()
    lines = [
        f"# {title}",
        "",
        f"> 生成时间：{datetime.now().astimezone().isoformat()}",
        f"> 目标库：教学agent（{config.IMA_KB_ID}）｜分类：{config.IMA_FOLDER_NAME}",
        "> 说明：本记录由本地认证服务自动生成，仅含脱敏身份、角色与时间，**不含密码与明文令牌**。",
        "",
        f"共 {len(records)} 条事件：",
        "",
        "| 时间 | 事件 | 角色 | 脱敏账号/编号 | 结果/说明 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in records:
        who = r.get("staff_id_masked") or r.get("account", "-")
        detail = r.get("feature") or r.get("reason") or "成功"
        perms = r.get("permissions")
        if perms:
            detail += f"（权限：{', '.join(perms)}）"
        lines.append(
            f"| {r.get('ts','-')} | {r.get('event','-')} | {r.get('role','-')} | "
            f"{who} | {detail} |"
        )
    lines.append("")
    return "\n".join(lines)


def save_export(path: str = None) -> str:
    """把 Markdown 导出到本地文件，便于人工/脚本上传 ima。"""
    target = path or str(config.DATA_DIR / "auth_audit_for_ima.md")
    with open(target, "w", encoding="utf-8") as f:
        f.write(export_markdown())
    return target


if __name__ == "__main__":
    print(export_markdown())
