# 认证服务接口说明（v1）

- 基地址：`http://127.0.0.1:8080`
- 除 `/health` 与 `/api/v1/audit/schema` 外，所有接口都需要认证。
- 认证方式：请求头 `Authorization: Bearer <access_token>`。
- 内容类型：请求体为 `application/json`。

## 统一响应格式

成功：
```json
{ "success": true, "message": "ok", "data": { ... } }
```
失败：
```json
{ "success": false, "error": { "code": "ERROR_CODE", "message": "错误说明", "details": {} } }
```

## 错误码一览

| 错误码 | HTTP | 含义 |
| --- | --- | --- |
| INVALID_REQUEST | 400 | 请求体非 JSON 对象 |
| MISSING_FIELD | 400 | 缺少必填字段（account/password） |
| INVALID_ACCOUNT | 400 | 账号格式非法 |
| INVALID_PASSWORD | 400 | 密码长度不足或含非法字符 |
| INVALID_CREDENTIALS | 401 | 账号或密码错误 |
| ACCOUNT_LOCKED | 429 | 连续失败 5 次，5 分钟内锁定 |
| ADAPTER_ERROR | 502 | 学校认证系统不可用/未配置 |
| TOKEN_MISSING | 401 | 缺少 Bearer 令牌 |
| TOKEN_INVALID | 401 | 令牌格式错误或不存在 |
| TOKEN_EXPIRED | 401 | 令牌过期（默认 1 小时） |
| TOKEN_REVOKED | 401 | 令牌已登出失效 |
| UNAUTHORIZED | 401 | 未认证 |
| FORBIDDEN | 403 | 已认证但角色无该功能权限 |
| NOT_FOUND | 404 | 功能/资源不存在 |
| METHOD_NOT_ALLOWED | 405 | 请求方法错误 |
| INTERNAL_ERROR | 500 | 服务端内部错误 |

---

## 接口清单

### 1. 健康检查 `GET /health`
无需认证。返回服务状态与当前适配器。

响应：`{ "success": true, "data": { "status": "up", "adapter": "mock" } }`

### 2. 登录 `POST /api/v1/auth/login`
无需认证。接收学校账号与密码，经适配层认证。

请求参数：
| 字段 | 类型 | 必填 | 规则 |
| --- | --- | --- | --- |
| account | string | 是 | 4-32 位字母开头的字母数字组合，或 6-20 位数字学号 |
| password | string | 是 | 8-128 位 |

请求示例：
```json
{ "account": "T20250012", "password": " Teach@2025 " }
```
成功响应（200）：
```json
{
  "success": true,
  "message": "登录成功",
  "data": {
    "access_token": "ZxSRcSO4...",
    "token_type": "Bearer",
    "expires_in": 3600,
    "expires_at": "2026-12-17T09:40:21+00:00",
    "user": {
      "user_id": "u-t-001",
      "staff_id_masked": "T2******12",
      "name": "李老师",
      "role": "teacher",
      "role_label": "任课教师",
      "department": "计算机学院"
    },
    "permissions": ["F1", "F2", "F3", "F4", "F5", "F6"]
  }
}
```
可能错误：`INVALID_REQUEST` / `MISSING_FIELD` / `INVALID_ACCOUNT` / `INVALID_PASSWORD` / `INVALID_CREDENTIALS` / `ACCOUNT_LOCKED` / `ADAPTER_ERROR`

### 3. 令牌校验 `GET /api/v1/auth/verify`
需认证。供智能体调用，校验令牌有效性并返回身份与权限，不刷新令牌。

请求头：`Authorization: Bearer <token>`
成功响应（200）：`data` 含 `valid: true`、`user`、`permissions`、`expires_at`。
可能错误：`TOKEN_MISSING` / `TOKEN_INVALID` / `TOKEN_EXPIRED` / `TOKEN_REVOKED`

### 4. 当前身份 `GET /api/v1/auth/me`
需认证。返回当前用户身份与权限。错误同「令牌校验」。

### 5. 功能清单 `GET /api/v1/features`
需认证。返回 F1-F6 各项对当前角色是否可用（`allowed`）。

### 6. 功能调用入口 `POST /api/v1/features/{feature}/invoke`
需认证。`{feature}` 为 `F1`~`F6`、`F19`、`F20`、`publish`（v1.2 新增）。**这是权限拦截的关键接口**：未认证返回 401，令牌失效返回 401，角色无权限返回 403，通过后才放行并记录审计。
- `F19` 课程上下文与进度管理（教师/教务）
- `F20` 通知邮件授权代发（教师/教务，**默认关闭**：`AUTH_MAIL_SEND_ENABLED=1` 才放行；关闭时返回 403，提示阶段 1 仅用通知草稿/复制）
- `publish` 生成物确认入库（教师/教务；学生无此权限，403）
- 管理员仅 F1/F2；学生/访客全部 403

请求头：`Authorization: Bearer <token>`
请求体：任意 JSON（功能参数，仅回显键名，业务执行交给对应技能）。

成功响应（200）：
```json
{
  "success": true, "message": "已授权",
  "data": {
    "authorized": true, "feature": "F3",
    "feature_name": "课程大纲与教案生成",
    "user_id": "u-t-001", "role": "teacher"
  }
}
```
可能错误：`NOT_FOUND`（feature 不存在）/ `TOKEN_*` / `FORBIDDEN`

### 7. 登出 `POST /api/v1/auth/logout`
需认证。撤销当前令牌，使其立即失效。

成功响应（200）：`{ "success": true, "data": { "revoked": true }, "message": "已登出" }`
此后用该令牌调用任何接口返回 `TOKEN_REVOKED`。

### 8. 存储结构自检 `GET /api/v1/audit/schema`
无需认证（演示用）。返回数据库表结构，可验证系统中**不存在任何密码字段**。

---

## 角色-功能权限矩阵（v1.2）

| 角色 code | 中文 | F1 政策 | F2 检索 | F3 教案 | F4 PPT | F5 试卷 | F6 通知 | F19 课程上下文 | F20 邮件代发 | publish 入库 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| teacher | 任课教师 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓（默认关闭） | ✓ |
| academic_affairs | 教务老师 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓（默认关闭） | ✓ |
| admin | 管理员 | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗（可下架/审计） |
| student | 学生 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗（禁止入库） |
| guest | 访客 | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ |

> 矩阵在 `config.py` 的 `ROLE_PERMISSIONS` 中集中维护，可按学校要求调整。
> F20 开关：环境变量 `AUTH_MAIL_SEND_ENABLED` 默认 `0`（关闭）；开启后仍需服务端 `confirm_token` + 白名单收件人 + 教师确认才能发送。

## 演示账号（mock 适配器）

| 账号 | 密码 | 角色 |
| --- | --- | --- |
| T20250012 | ` Teach@2025 ` | 任课教师 |
| T20250013 | ` Teach@2025 ` | 教务老师 |
| ADMIN001 | ` Admin@2025 ` | 管理员 |
| 2025123456 | ` Stu@2025! ` | 学生 |

> 密码前后的空格是有意设计的演示值（校验时保留 password 原样）。演示账号仅用于本地测试，生产环境必须切换到 school 适配器。

## 安全设计说明

1. **不保存明文密码**：数据库 `users` 表无任何密码列；密码只在适配层内校验，认证完成即丢弃。
2. **令牌只存哈希**：`sessions` 表保存 `token_hash`（SHA-256），明文令牌仅在登录响应中出现一次。
3. **令牌失效三重判定**：不存在/格式错 → `TOKEN_INVALID`；过期 → `TOKEN_EXPIRED`；已登出 → `TOKEN_REVOKED`。
4. **权限拦截前置**：所有功能入口先过身份与权限校验，未认证或越权在业务执行前被拦截。
5. **输入校验**：账号白名单正则、密码长度与字符校验、必填字段检查，全部返回标准错误码。
6. **失败锁定**：同一账号连续失败 5 次，5 分钟内锁定，防暴力破解。
7. **审计与脱敏**：登录/校验/拒绝事件写入 JSONL，教工号与 IP 脱敏，不含密码与明文令牌；可通过 `ima_sync.py` 同步到 ima 共享知识库。
