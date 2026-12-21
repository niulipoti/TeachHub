# _archive · 整理隔离区

> 2026-12-21 整理时移入。**只隔离、不删除**；其中文件均未损坏，确认不再需要前请保留。
> 如需恢复：按「原路径」把文件移回即可。

## 已归档清单

| 现位置 | 原路径 | 归档原因 |
| --- | --- | --- |
| `prompt/学生侧智能体-提示词集.md` | `prompt/学生侧智能体-提示词集.md` | v1.0（2026-12-17）已被 `prompt/教学智助-v1.9-学生侧提示词-v1.1.md` 取代 |
| `config-local/runtime-backup/auth_state.v19-prepackage.json` | `config-local/runtime-backup/` 同名 | 旧版打包前状态快照，仅最新 `auth_state.v112-prepackage.json` 及 `auth_state.test.json` 保留原位 |
| `config-local/runtime-backup/auth_state.v110-prepackage.json` | 同上 | 同上 |
| `config-local/runtime-backup/auth_state.v111-prepackage.json` | 同上 | 同上 |
| `cancelled-auth-service-data/auth.db` | `_cancelled/third-iteration-auth-service/data/auth.db` | 已取消服务的运行时数据库（SQLite，含账号数据，不入库） |
| `cancelled-auth-service-data/auth_audit.jsonl` | `_cancelled/third-iteration-auth-service/data/auth_audit.jsonl` | 运行时审计日志（不入库） |
| `cancelled-auth-service-data/server.log` | `_cancelled/third-iteration-auth-service/data/server.log` | 运行日志（不入库） |

说明：`_cancelled/third-iteration-auth-service/data/auth_audit_for_ima.md` 属说明文档，仍在原位；`_cancelled` 全部 `.py` 源码保持不动。
