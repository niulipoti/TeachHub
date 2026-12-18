"""端到端 HTTP 自检：需先运行 python run.py 启动服务。

运行： python tests/e2e_check.py
"""
import json
import requests

BASE = "http://127.0.0.1:8080"


def show(label, resp):
    print(f"\n=== {label} === [HTTP {resp.status_code}]")
    print(json.dumps(resp.json(), ensure_ascii=False, indent=2))


def main():
    s = requests.Session()

    r = s.get(f"{BASE}/health", timeout=5)
    show("1 健康检查", r)

    r = s.post(f"{BASE}/api/v1/auth/login", json={
        "account": "T20250012", "password": " Teach@2025 "
    }, timeout=5)
    show("2 教师登录", r)
    token = r.json()["data"]["access_token"]
    H = {"Authorization": f"Bearer {token}"}

    show("3 令牌校验", s.get(f"{BASE}/api/v1/auth/verify", headers=H, timeout=5))
    show("4 当前身份", s.get(f"{BASE}/api/v1/auth/me", headers=H, timeout=5))
    show("5 教师访问 F3（应授权）", s.post(
        f"{BASE}/api/v1/features/F3/invoke", headers=H,
        json={"course": "数据结构", "semester": "2025-2"}, timeout=5))
    show("5b 教师访问 F19 课程上下文（应授权）", s.post(
        f"{BASE}/api/v1/features/F19/invoke", headers=H,
        json={"action": "view"}, timeout=5))
    show("5c 教师访问 publish 入库（应授权）", s.post(
        f"{BASE}/api/v1/features/publish/invoke", headers=H,
        json={"destination": "personal"}, timeout=5))
    show("5d 教师访问 F20 邮件代发（默认关闭，应 403）", s.post(
        f"{BASE}/api/v1/features/F20/invoke", headers=H, json={}, timeout=5))

    show("6 无令牌访问（应 401）", s.post(
        f"{BASE}/api/v1/features/F3/invoke", json={}, timeout=5))
    show("7 无效令牌（应 401）", s.get(
        f"{BASE}/api/v1/auth/verify",
        headers={"Authorization": "Bearer fake.token"}, timeout=5))

    # 管理员越权：管理员只有 F1/F2
    r = s.post(f"{BASE}/api/v1/auth/login", json={
        "account": "ADMIN001", "password": " Admin@2025 "
    }, timeout=5)
    atoken = r.json()["data"]["access_token"]
    show("8 管理员登录", r)
    show("9 管理员访问 F3（应 403）", s.post(
        f"{BASE}/api/v1/features/F3/invoke",
        headers={"Authorization": f"Bearer {atoken}"}, json={}, timeout=5))

    # 学生禁止入库（CR-06）：学生无 publish 权限，直接 403
    r = s.post(f"{BASE}/api/v1/auth/login", json={
        "account": "2025123456", "password": " Stu@2025! "
    }, timeout=5)
    stoken = r.json()["data"]["access_token"]
    show("9b 学生登录", r)
    show("9c 学生访问 publish 入库（应 403）", s.post(
        f"{BASE}/api/v1/features/publish/invoke",
        headers={"Authorization": f"Bearer {stoken}"}, json={}, timeout=5))

    # 错误密码校验
    show("10 错误密码（应 401）", s.post(f"{BASE}/api/v1/auth/login", json={
        "account": "T20250012", "password": "WrongPass1"
    }, timeout=5))
    show("11 弱密码输入（应 400）", s.post(f"{BASE}/api/v1/auth/login", json={
        "account": "T20250012", "password": "123"
    }, timeout=5))

    # 登出与失效
    show("12 登出", s.post(f"{BASE}/api/v1/auth/logout", headers=H, timeout=5))
    show("13 登出后令牌失效（应 401）", s.get(
        f"{BASE}/api/v1/auth/verify", headers=H, timeout=5))

    show("14 存储结构自检（无密码字段）", s.get(f"{BASE}/api/v1/audit/schema", timeout=5))


if __name__ == "__main__":
    main()
