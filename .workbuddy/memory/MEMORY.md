# 项目长期约定 — 高校智能辅助智能体

## 资料/数据存储约定（用户明确要求，长期生效）

- **今后本项目的所有资料和数据都放在当前账号 ima 的「教学agent」共享知识库内**，不再散落本地。
- 共享库信息：名称「教学agent」，ID `ima_kb_Jc4VL0Jd`，创建者毛利小六郎，个人账号下可写入。
- 库内结构：
  - `D1交付物-教师侧/`（folder_7539230838378588）：用户已上传的 16 份 D1 交付物。
  - `核心资料/`（folder_7539244348215007）：提示词集、PRD、课程大纲草案、认证服务 API.md/README.md、v1.2/v1.3 说明。
  - `认证审计/`（folder_7539248408315733）：认证服务脱敏登录审计记录。
  - 2026-12-18 新建 00–06 目录骨架（对应知识库规范）：`00_元数据`、`01_政策制度`、`02_教学资料`、`03_流程SOP`、`04_数据字典`、`05_约束规则`、`06_共享知识库`；**01–06 为共享只读语料区，被分享用户共用**，目前多数为空待补内容。
- 新资料上传默认走「核心资料」文件夹或按用户指定归类；上传前先查库避免重复。

## 共享分发与知识库挂载约定（2026-12-18 用户明确要求）

- 打包分享给其他用户时：**01–06 一律读取 ima 共享知识库「教学agent」**（只读、所有用户同一份）；**个人本地生成内容仍保存在本地 `knowledge-base/07_个人资料库/<user_id>/`**，不上传共享库、不随包分发。
- 挂载配置 `teaching-hub/config/knowledge_base.json`；规范 `references/knowledge-base-structure.md` §1.1；总控铁律 16。
- **打包前必做**：运行时 `config/identity.json`（含真实姓名）不能进分享包——当前已移至 `高校智能辅助智能体/config-local/identity.local.json` 备份；`package_expert.py` 不自动排除，需确保专家包 config 下只剩 `.example.json` 与 `knowledge_base.json`。已校验 v1.3 zip 23 文件不含敏感项。

## ima 连接器操作要点

- 只连了 ima 个人版一个连接器，写操作直接用它，无需询问选边。
- 连接器**不支持创建知识库本体**，也不支持删除/移动/重命名条目；传错只能去 ima 客户端处理，故上传前务必确认范围。
- 本地文件入库三步：`create_media`（file_size 必须与实际字节完全一致）→ 用返回的预签名 URL HTTP PUT 上传（auth_headers 原样带：Content-Type/Content-Length/x-cos-acl）→ `add_knowledge` 入库。
- MIME 对照表**没有 zip**，禁止用 octet-stream 兜底；zip 类安装包无法上传，需改走其他渠道提示用户。
- 导入异步：刚 add_knowledge 后条目可能 media_state=1（解析中），属正常，稍后可查。

## 项目背景

- 目标：构建一个覆盖高校全角色的通用智能体，以教师侧 F1–F6 为起点，后续在同体上扩展多角色/多技能。
- 已创建 Agent 型专家「教学智助 teaching-hub」（已注册到专家中心），当前 **v1.4.0**（2026-12-18 按需求变更文档 CR-01~CR-06 升级 + v1.3 共享分发挂载边界 + v1.4 取消第三迭代认证服务）：10 个技能 = F1–F6 + profile-setup（CR-03 画像）+ course-context（F19）+ notice-mail（F20，默认关闭授权代发）+ artifact-archive（CR-06 草案不入库/教师确认后共享或个人分流）；总控与知识库规范同步 v1.2/v1.3/v1.4；位于 `~/.workbuddy/plugins/marketplaces/my-experts/plugins/teaching-hub`，分发说明 `教学智助-v1.2-需求变更落实说明.md`、`教学智助-v1.3-共享分发与知识库挂载说明.md`、`教学智助-v1.4-取消第三迭代说明.md`。
- 关键红线（v1.2）：原文引用块可核对；画像最小必要+告知同意+脱敏；PPT/Word 统一模板含 logo/封面/封底；F20 邮件阶段1仅草稿/复制、授权代发默认关闭；草案不入任何库，成品须教师 confirm_token + 去向二选一（未选默认个人资料库）；学生无 publish 权限直接 403；生成物不得作政策依据。
- 第三个迭代（本地认证服务 auth-service）**已按要求取消（2026-12-18 11:03 用户指令）**：代码归档至 `C:\Users\niubozheng\Desktop\高校智能辅助智能体\_cancelled\third-iteration-auth-service\`（未删除，git 可恢复），不随专家包分发、不被智能体调用；8080 无监听。专家身份门禁与权限校验只认本机 `config/identity.json`（role/user_id/permissions/status/consent），不依赖外部登录/令牌。
- 专家包保留全部其他功能：F1–F6、F19、F20、publish、画像采集、统一模板、原文核对、v1.3 共享挂载；CR-05/06 `confirm_token` 确认门禁独立于认证服务，继续保留。
