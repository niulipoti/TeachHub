# 用户登录鉴权接口（独立服务）

依据 `需求.txt` 与 `userlogin.zip` 原样还原：FastAPI 实现，CSV 存储，无需数据库。

## 运行

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

测试：

```bash
python -m pytest -q
```

## 接口契约

`POST /auth`

请求体：

```json
{ "phone": "13800138000", "password": "123456" }
```

- `phone`：11 位手机号，须匹配 `^1\d{10}$`，否则返回 422。
- `password`：密码字符串。

响应体：

```json
{ "is_user": true, "name": "张伟", "role": "教师" }
```

- 命中用户：`is_user=true`，并返回 `name` 与 `role`（教师 / 学生 / 管理员）。
- 未命中（密码错误或手机号不存在）：`is_user=false`，`name`、`role` 为 `null`（HTTP 200）。

用户数据来自同目录 `users.csv`（UTF-8 BOM）。

## 边界说明

本服务是**独立运行的演示/工具服务**，严格复刻压缩包需求：仅提供 `/auth` 单接口，不含令牌、会话或角色权限（F1–F6 等）逻辑。

它**不参与**"教学智助"智能体的身份门禁与权限校验——智能体身份仍只认本机 `config/identity.json`（role / user_id / permissions / status / consent），不依赖、不调用本服务。手机号仅作为本服务的内部登录凭据，不应在智能体对话、知识库或审计日志中采集与输出。
