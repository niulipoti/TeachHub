# 高校智能辅助智能体 · 工作区

> 教学模拟场景（人物、政策、课程、数据均为虚构，仅用于课程实训）。
> 当前产品版本：**教学智助 `teaching-hub` v2.1.0（24 技能，问答来源展示）**，交付包 `data/teaching-hub.zip`。
> 专家包本体注册在 `~/.workbuddy/plugins/marketplaces/my-experts/plugins/teaching-hub`，本仓库是其需求、提示词、演示数据与迭代记录。

## 目录地图

| 目录 | 放什么 | 说明 |
| --- | --- | --- |
| `require/` | 需求文档：PRD v1.1、需求变更 v1.2、v1.3/v1.4 说明、需求变更 2、v1.9 学生侧三件套、v1.10 运营侧需求文档 | 历史版本全部保留，供追溯 |
| `prompt/` | 提示词集：教师侧 v1.1、学生侧 v1.1（v1.9 衔接版）、数据运营侧、知识库迁移执行提示词 | 学生侧 v1.0 已归档至 `_archive/prompt/` |
| `iteration/` | 迭代实施说明：v1.7 → v2.1（知识库迁移、需求3鉴权、学生侧、运营侧、线上接口、文档美化、大版本发布、成绩数据导入、问答来源展示） | 每版一份，最新为 v2.1 |
| `data/` | 演示数据与交付物：`政策文件库/`、`教务系统/`、`选课系统/` 共 8 份 CSV（虚构脱敏；含 2026-12-22 从《学生课程成绩汇总》导入的学生信息/课程/选课三表）；`teaching-hub.zip`；《数据结构》课件草案 pptx | 数据只读；草案只写会话级、不落库 |
| `userlogin/` | 本地 FastAPI 登录鉴权替身（`main.py` / `test_main.py` / 接口文档 / 需求） | 线上默认 `http://43.142.121.126:8888`；`users.csv` 明文账号不入库 |
| `knowledge-base/` | `07_个人资料库/README.md`：本机个人成品区约定（按 `<user_id>` 隔离、不上传） | 01–06 语料在 ima 共享知识库「教学agent」（`ima_kb_Jc4VL0Jd`），只读 |
| `_cancelled/` | 已取消的第三迭代本地认证服务（原 `auth-service`，Flask + SQLite）全套源码与文档 | v1.4 取消，保留归档不随包分发 |
| `_archive/` | 本次整理隔离的过时资料与运行产物（见 `_archive/README.md`） | 仅隔离，未删除，可原样移回 |
| `config-local/` | 本机敏感配置：真实身份 `identity.local.json`、`runtime/` 备份 | 不入库、不打包，勿删 |
| `.workbuddy/` | 项目记忆与每日工作日志 | 系统目录，勿删 |
| `.gitignore` | 排除缓存、数据库/日志、`config-local/`、`userlogin/users.csv` | 仓库只跟踪干净可分发内容 |

## 主要交付物

- 交付包：`data/teaching-hub.zip`（v2.1.0，24 技能，46 文件，约 316 KB）
- 需求基线：`require/高校教学辅助智能体-产品需求文档(PRD).md`（v1.1，F1–F18）
- 最新迭代：`iteration/教学智助-v2.1-来源展示能力实施说明.md`（前序：`iteration/教学智助-v2.0.1-学生成绩数据导入说明.md`、`iteration/教学智助-v2.0-里程碑版本说明.md`）
- 权限矩阵唯一脚本实现：`identity-auth/scripts/auth_client.py`（三处 21 项映射，以专家包内为准）

## 约定速记

- 草案不入任何库；成品须 `confirm_token` + 去向二选一（默认个人资料库）。
- 共享知识库唯一事实源；不可达统一话术，禁本地兜底；敏感规则不展开。
- 打包前移出运行时文件（`config/auth_state.json`、`config/identity.json`、`runtime/`），`config/` 仅留 `.example.json` 等。
- 问答来源展示（v2.1）：回答标明依据文件全名 + 直接相关片段/摘要 + 对应结论；多来源按相关度列主要文件；未找到依据固定写"未找到相关文件"。
- 文档内引用的旧路径 `prompt/学生侧智能体-提示词集.md` 现已位于 `_archive/prompt/`。
