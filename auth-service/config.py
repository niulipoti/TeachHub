"""认证服务配置。

所有可替换项集中于此，便于对接不同学校认证系统。
"""
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "auth.db"
AUDIT_LOG_PATH = DATA_DIR / "auth_audit.jsonl"

# 服务监听
HOST = os.getenv("AUTH_HOST", "127.0.0.1")
PORT = int(os.getenv("AUTH_PORT", "8080"))

# 令牌有效期（秒），默认 1 小时
TOKEN_TTL_SECONDS = int(os.getenv("AUTH_TOKEN_TTL", "3600"))

# 认证适配器：mock（演示） / school（对接学校系统）
AUTH_ADAPTER = os.getenv("AUTH_ADAPTER", "mock")

# 连续登录失败锁定阈值与窗口（秒）
MAX_FAILED_ATTEMPTS = int(os.getenv("AUTH_MAX_FAILED", "5"))
FAILED_WINDOW_SECONDS = int(os.getenv("AUTH_FAILED_WINDOW", "300"))

# ima 目标共享知识库（登录信息落库目标）
IMA_KB_ID = os.getenv("IMA_KB_ID", "ima_kb_Jc4VL0Jd")
IMA_FOLDER_NAME = os.getenv("IMA_FOLDER_NAME", "认证审计")

# 角色-功能权限矩阵（默认，与专家包一致）
# F1 政策问答 / F2 资料检索 / F3 教案 / F4 PPT / F5 试卷 / F6 通知
ROLE_PERMISSIONS = {
    "teacher":         {"F1", "F2", "F3", "F4", "F5", "F6"},
    "academic_affairs": {"F1", "F2", "F3", "F4", "F5", "F6"},
    "admin":           {"F1", "F2"},
    "student":         set(),
    "guest":           set(),
}

# 角色中文名
ROLE_LABELS = {
    "teacher": "任课教师",
    "academic_affairs": "教务老师",
    "admin": "管理员",
    "student": "学生",
    "guest": "访客",
}

# 功能清单
FEATURES = {
    "F1": "教学制度与政策问答",
    "F2": "教学资料检索与引用",
    "F3": "课程大纲与教案生成",
    "F4": "PPT课件大纲生成",
    "F5": "习题与试卷草拟",
    "F6": "教学通知草拟",
}
