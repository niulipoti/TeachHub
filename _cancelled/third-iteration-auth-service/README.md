# 认证服务（auth-service）

本地运行于 `http://127.0.0.1:8080` 的基础身份验证系统，供 AI / 智能体调用以验证用户身份、拦截越权访问。零第三方服务依赖，Flask 已预装。

## 快速开始

```bash
cd auth-service
python run.py
# 输出：[auth-service] listening http://127.0.0.1:8080
```

另开终端跑自检：
```bash
python tests/e2e_check.py          # 端到端 HTTP 测试
python -m unittest discover -s tests -v   # 18 项单元测试
```

## 目录结构

```
auth-service/
├── config.py            配置：端口、TTL、权限矩阵、适配器选择
├── errors.py            统一错误码与响应结构
├── validation.py        账号/密码/令牌输入校验
├── store.py             SQLite 存储（无密码列，令牌只存哈希）
├── auth_service.py      登录/令牌/权限/审计核心逻辑
├── app.py               Flask 应用与接口
├── run.py               启动入口（含启动自检）
├── ima_sync.py          登录审计脱敏导出（供 ima 同步）
├── adapters/
│   ├── base.py          认证适配器抽象基类
│   ├── mock_adapter.py  演示适配器
│   └── school_adapter.py 学校 HTTP 认证适配器
├── tests/               单元测试 + 端到端自检
└── data/                运行时数据（auth.db / 审计日志）
```

## 对接学校认证系统（可替换适配层）

业务层只依赖 `adapters/base.py` 的 `AuthAdapter` 抽象，替换认证后端不改业务代码：

1. 环境变量 `AUTH_ADAPTER=school`
2. 配置学校接口：
   ```bash
   export SCHOOL_AUTH_URL=https://sso.school.edu.cn/api/auth   # 必须 HTTPS
   export SCHOOL_AUTH_TIMEOUT=5
   export SCHOOL_AUTH_TOKEN=<网关密钥，可选>
   ```
3. 学校接口约定：`POST {account, password}` → `{code: "0", data: {user_id, staff_id, name, role, department}}`
4. 若学校接口字段名不同，只需在 `school_adapter.py` 的 `authenticate()` 里调整映射；敏感字段（password/token/secret 等）在适配层内被白名单过滤，绝不外传。

如需对接 LDAP / CAS / 数据库，仿照 `school_adapter.py` 新建一个适配器类并实现 `authenticate()`，在 `adapters/__init__.py` 的 `get_adapter()` 注册即可。

## 角色与权限

默认矩阵（见 `config.py` 的 `ROLE_PERMISSIONS`，与专家包 v1.2 一致）：
- 任课教师 / 教务老师：F1–F6、F19 课程上下文、F20 邮件代发、publish 确认入库
- 管理员：仅 F1、F2（只读）
- 学生 / 访客：无；学生调用 publish 直接 403（CR-06 禁止学生入库）

F20 邮件授权代发默认关闭（`AUTH_MAIL_SEND_ENABLED` 默认 `0`）：关闭时返回 403，阶段 1 仅用通知草稿/复制（F6）；开启后仍需服务端 `confirm_token` + 白名单收件人 + 教师确认。

智能体调用功能前必须携带令牌访问 `POST /api/v1/features/{feature}/invoke`，未认证 401、越权 403，通过后才会执行对应技能。

## 登录信息落 ima

认证服务按最小权限原则不持有任何 ima 凭证。登录/校验/拒绝事件脱敏后写入 `data/auth_audit.jsonl`，再由 WorkBuddy 会话（持有 ima 连接器）同步：

```bash
python ima_sync.py              # 打印 Markdown 形式的脱敏审计记录
python -c "import ima_sync; print(ima_sync.save_export())"   # 导出到 data/
```

导出的 Markdown 不含密码、不含明文令牌、教工号与 IP 已脱敏，可上传到 ima「教学agent」共享知识库的「认证审计」分类。

## 安全特性

- 数据库无任何密码字段（`/api/v1/audit/schema` 可自检）
- 令牌仅以 SHA-256 哈希落库
- 令牌生命周期：创建 → 校验 → 过期/撤销失效
- 输入校验 + 统一错误码 + 失败锁定
- 全链路权限拦截、审计留痕、敏感信息脱敏

## 演示账号

见 `API.md` 末尾。生产环境务必切换到 school 适配器并移除演示账号。
