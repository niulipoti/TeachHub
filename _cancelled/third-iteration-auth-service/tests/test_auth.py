"""认证服务测试（标准库 unittest，无需 pytest）。

覆盖：输入校验 / 令牌生命周期 / 权限拦截 / 错误场景 / 密码不泄露 / ima 脱敏。
运行： python -m unittest discover -s tests -v
"""
import os
import sys
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import store
import auth_service
import config
from errors import AuthError, ErrorCode
from validation import validate_login_payload, validate_token_header


class AuthServiceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "auth.db"
        self.audit = Path(self.tmp.name) / "audit.jsonl"
        self._patch = mock.patch.multiple(
            config,
            DB_PATH=self.db,
            AUDIT_LOG_PATH=self.audit,
            MAX_FAILED_ATTEMPTS=5,
        )
        self._patch.start()
        auth_service._failed_attempts.clear()
        # 还原权限矩阵（防止测试间互相污染）
        config.ROLE_PERMISSIONS["teacher"] = {"F1", "F2", "F3", "F4", "F5", "F6"}
        config.ROLE_PERMISSIONS["admin"] = {"F1", "F2"}
        config.ROLE_PERMISSIONS["student"] = set()
        store.init_db()

    def tearDown(self):
        self._patch.stop()
        self.tmp.cleanup()

    # ---------- 输入校验 ----------
    def test_missing_field(self):
        with self.assertRaises(AuthError) as c:
            validate_login_payload({"account": "T20250012"})
        self.assertEqual(c.exception.code, ErrorCode.MISSING_FIELD)

    def test_invalid_account_format(self):
        with self.assertRaises(AuthError) as c:
            validate_login_payload({"account": "bad account!", "password": "Teach@2025x"})
        self.assertEqual(c.exception.code, ErrorCode.INVALID_ACCOUNT)

    def test_short_password(self):
        with self.assertRaises(AuthError) as c:
            validate_login_payload({"account": "T20250012", "password": "123"})
        self.assertEqual(c.exception.code, ErrorCode.INVALID_PASSWORD)

    def test_valid_payload_strips_account(self):
        acc, pwd = validate_login_payload({"account": "  T20250012  ", "password": " Teach@2025 "})
        self.assertEqual(acc, "T20250012")
        self.assertEqual(pwd, " Teach@2025 ")

    def test_token_header_format(self):
        self.assertEqual(validate_token_header("Bearer abc.def"), "abc.def")
        with self.assertRaises(AuthError) as c:
            validate_token_header("Basic abc")
        self.assertEqual(c.exception.code, ErrorCode.TOKEN_INVALID)

    # ---------- 登录与身份 ----------
    def test_login_success(self):
        data = auth_service.login("T20250012", " Teach@2025 ")
        self.assertTrue(data["access_token"])
        self.assertEqual(data["user"]["role"], "teacher")
        self.assertEqual(set(data["permissions"]), {"F1", "F2", "F3", "F4", "F5", "F6"})
        self.assertIn("*", data["user"]["staff_id_masked"])

    def test_login_wrong_password(self):
        with self.assertRaises(AuthError) as c:
            auth_service.login("T20250012", "WrongPass1")
        self.assertEqual(c.exception.code, ErrorCode.INVALID_CREDENTIALS)

    def test_database_has_no_password_column(self):
        for cols in store.schema_snapshot().values():
            self.assertFalse({"password", "passwd", "pwd", "password_hash"} & set(c.lower() for c in cols))

    def test_no_plaintext_token_or_password_in_db(self):
        token = auth_service.login("T20250012", " Teach@2025 ")["access_token"]
        conn = sqlite3.connect(str(self.db))
        blob = str(conn.execute("SELECT * FROM sessions").fetchall())
        conn.close()
        self.assertNotIn(token, blob)
        self.assertNotIn("Teach@2025", blob)

    # ---------- 令牌生命周期 ----------
    def test_verify_valid_token(self):
        token = auth_service.login("T20250012", " Teach@2025 ")["access_token"]
        result = auth_service.verify(token)
        self.assertTrue(result["valid"])
        self.assertEqual(result["user"]["role"], "teacher")

    def test_verify_invalid_token(self):
        with self.assertRaises(AuthError) as c:
            auth_service.verify("not-a-real-token")
        self.assertEqual(c.exception.code, ErrorCode.TOKEN_INVALID)

    def test_logout_revokes_token(self):
        token = auth_service.login("T20250012", " Teach@2025 ")["access_token"]
        auth_service.logout(token)
        with self.assertRaises(AuthError) as c:
            auth_service.verify(token)
        self.assertEqual(c.exception.code, ErrorCode.TOKEN_REVOKED)

    def test_expired_token(self):
        token = auth_service.login("T20250012", " Teach@2025 ")["access_token"]
        past = (datetime.now(timezone.utc) - timedelta(seconds=10)).isoformat()
        conn = sqlite3.connect(str(self.db))
        conn.execute("UPDATE sessions SET expires_at = ?", (past,))
        conn.commit()
        conn.close()
        with self.assertRaises(AuthError) as c:
            auth_service.verify(token)
        self.assertEqual(c.exception.code, ErrorCode.TOKEN_EXPIRED)

    # ---------- 权限拦截 ----------
    def test_teacher_can_access_all(self):
        token = auth_service.login("T20250012", " Teach@2025 ")["access_token"]
        for f in ["F1", "F2", "F3", "F4", "F5", "F6"]:
            auth_service.require_permission(token, f)

    def test_admin_denied_generation(self):
        token = auth_service.login("ADMIN001", " Admin@2025 ")["access_token"]
        auth_service.require_permission(token, "F1")
        with self.assertRaises(AuthError) as c:
            auth_service.require_permission(token, "F3")
        self.assertEqual(c.exception.code, ErrorCode.FORBIDDEN)

    def test_student_denied_all(self):
        token = auth_service.login("2025123456", " Stu@2025! ")["access_token"]
        with self.assertRaises(AuthError) as c:
            auth_service.require_permission(token, "F1")
        self.assertEqual(c.exception.code, ErrorCode.FORBIDDEN)

    # ---------- 失败锁定 ----------
    def test_account_lock(self):
        config.MAX_FAILED_ATTEMPTS = 3
        for _ in range(3):
            with self.assertRaises(AuthError):
                auth_service.login("T20250012", "WrongPass1")
        with self.assertRaises(AuthError) as c:
            auth_service.login("T20250012", " Teach@2025 ")
        self.assertEqual(c.exception.code, ErrorCode.ACCOUNT_LOCKED)

    # ---------- ima 脱敏 ----------
    def test_ima_export_no_secrets(self):
        auth_service.login("T20250012", " Teach@2025 ")
        import ima_sync
        md = ima_sync.export_markdown()
        self.assertNotIn("Teach@2025", md)
        self.assertIn("LOGIN_SUCCESS", md)


if __name__ == "__main__":
    unittest.main()
