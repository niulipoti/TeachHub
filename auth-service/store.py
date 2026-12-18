"""SQLite 存储层。

安全约束（代码级保证）：
  1. users 表【没有任何密码列】，只保存必要身份信息 + 角色。
  2. sessions 表只保存令牌的 SHA-256 哈希，不保存明文令牌。
  3. 审计日志单独 JSONL 落盘，不含密码、不含明文令牌。
"""
import hashlib
import json
import sqlite3
import threading
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Optional, Dict, Any, List

import config

_write_lock = threading.Lock()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def token_hash(token: str) -> str:
    """令牌只以哈希形式落库。"""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


@contextmanager
def _connect():
    """连接上下文：确保每次操作后连接都被关闭（Windows 上文件句柄尤其关键）。"""
    conn = sqlite3.connect(str(config.DB_PATH), timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                user_id      TEXT PRIMARY KEY,       -- 学校系统唯一标识（脱敏后）
                staff_id     TEXT NOT NULL,          -- 教工号/学号（输出时脱敏）
                name         TEXT NOT NULL,          -- 姓名
                role         TEXT NOT NULL,          -- 角色 code
                department   TEXT DEFAULT '',
                status       TEXT DEFAULT 'active',
                created_at   TEXT NOT NULL,
                last_login_at TEXT
            );

            CREATE TABLE IF NOT EXISTS sessions (
                token_hash   TEXT PRIMARY KEY,       -- 令牌哈希，绝不存明文
                user_id      TEXT NOT NULL,
                role         TEXT NOT NULL,
                created_at   TEXT NOT NULL,
                expires_at   TEXT NOT NULL,          -- ISO 时间
                revoked      INTEGER DEFAULT 0,
                revoked_at   TEXT,
                last_seen_at TEXT,
                ip_masked    TEXT DEFAULT '',
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            );

            CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
            """
        )


def upsert_user(identity: Dict[str, Any]) -> None:
    """认证成功后写入/更新必要身份信息。identity 由适配层返回，保证不含密码。"""
    allowed = {"user_id", "staff_id", "name", "role", "department"}
    clean = {k: str(identity.get(k, "") or "") for k in allowed}
    if not clean["user_id"] or not clean["role"]:
        raise ValueError("identity 缺少 user_id 或 role")
    with _write_lock, _connect() as conn:
        conn.execute(
            """
            INSERT INTO users (user_id, staff_id, name, role, department, status, created_at, last_login_at)
            VALUES (:user_id, :staff_id, :name, :role, :department, 'active', :now, :now)
            ON CONFLICT(user_id) DO UPDATE SET
                staff_id=excluded.staff_id,
                name=excluded.name,
                role=excluded.role,
                department=excluded.department,
                status='active',
                last_login_at=excluded.last_login_at
            """,
            {**clean, "now": _now()},
        )


def get_user(user_id: str) -> Optional[Dict[str, Any]]:
    with _connect() as conn:
        row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
    return dict(row) if row else None


def create_session(plain_token: str, user_id: str, role: str,
                   expires_at: str, ip_masked: str = "") -> None:
    with _write_lock, _connect() as conn:
        conn.execute(
            """
            INSERT INTO sessions (token_hash, user_id, role, created_at, expires_at, revoked, ip_masked)
            VALUES (?, ?, ?, ?, ?, 0, ?)
            """,
            (token_hash(plain_token), user_id, role, _now(), expires_at, ip_masked),
        )


def get_session(plain_token: str) -> Optional[Dict[str, Any]]:
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM sessions WHERE token_hash = ?", (token_hash(plain_token),)
        ).fetchone()
    return dict(row) if row else None


def touch_session(plain_token: str) -> None:
    with _write_lock, _connect() as conn:
        conn.execute(
            "UPDATE sessions SET last_seen_at = ? WHERE token_hash = ?",
            (_now(), token_hash(plain_token)),
        )


def revoke_session(plain_token: str) -> bool:
    with _write_lock, _connect() as conn:
        cur = conn.execute(
            "UPDATE sessions SET revoked = 1, revoked_at = ? "
            "WHERE token_hash = ? AND revoked = 0",
            (_now(), token_hash(plain_token)),
        )
        return cur.rowcount > 0


def revoke_all_sessions(user_id: str) -> int:
    with _write_lock, _connect() as conn:
        cur = conn.execute(
            "UPDATE sessions SET revoked = 1, revoked_at = ? "
            "WHERE user_id = ? AND revoked = 0",
            (_now(), user_id),
        )
        return cur.rowcount


def cleanup_expired() -> int:
    """清理过期会话（可定期调用）。"""
    with _write_lock, _connect() as conn:
        cur = conn.execute("DELETE FROM sessions WHERE expires_at < ?", (_now(),))
        return cur.rowcount


def append_audit(entry: Dict[str, Any]) -> None:
    """登录/校验/拒绝等安全事件写入 JSONL 审计文件（供 ima 同步）。"""
    record = {"ts": _now(), **entry}
    with _write_lock:
        config.AUDIT_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(config.AUDIT_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")


def read_audit() -> List[Dict[str, Any]]:
    if not config.AUDIT_LOG_PATH.exists():
        return []
    out: List[Dict[str, Any]] = []
    with open(config.AUDIT_LOG_PATH, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    return out


def schema_snapshot() -> Dict[str, List[str]]:
    """返回表结构列名，用于自检数据库不含密码字段。"""
    with _connect() as conn:
        result = {}
        for (table,) in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall():
            result[table] = [row[1] for row in conn.execute(f"PRAGMA table_info({table})")]
        return result
