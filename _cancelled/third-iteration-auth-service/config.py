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

# 通知邮件授权代发开关（CR-05 / F20）：默认关闭，仅阶段 1 草稿/复制可用
MAIL_SEND_ENABLED = os.getenv("AUTH_MAIL_SEND_ENABLED", "0") == "1"

# ima 目标共享知识库（登录信息落库目标）
IMA_KB_ID = os.getenv("IMA_KB_ID", "ima_kb_Jc4VL0Jd")
IMA_FOLDER_NAME = os.getenv("IMA_FOLDER_NAME", "认证审计")

# 角色-功能权限矩阵（默认，与专家包 v1.2 一致）
# F1 政策 / F2 检索 / F3 教案 / F4 PPT / F5 试卷 / F6 通知
# F19 课程上下文 / F20 邮件授权代发（默认关闭） / publish 生成物确认入库
ROLE_PERMISSIONS = {
    "teacher":         {"F1", "F2", "F3", "F4", "F5", "F6", "F19", "F20", "publish"},
    "academic_affairs": {"F1", "F2", "F3", "F4", "F5", "F6", "F19", "F20", "publish"},
    # 管理员只读 F1/F2；可下架共享库/审计由管理端接口承担，不授予生成与发布
    "admin":           {"F1", "F2"},
    # 学生不得向任何资料库传入资料，无 upload/publish 权限，直接 403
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
    "F19": "课程上下文与进度管理",
    "F20": "通知邮件授权代发（默认关闭，阶段1仅草稿/复制）",
    "publish": "生成物确认入库（共享知识库/个人资料库）",
}
