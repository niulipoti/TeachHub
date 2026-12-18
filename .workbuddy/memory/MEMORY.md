# 项目长期约定 — 高校智能辅助智能体

## 资料/数据存储约定（用户明确要求，长期生效）

- **今后本项目的所有资料和数据都放在当前账号 ima 的「教学agent」共享知识库内**，不再散落本地。
- 共享库信息：名称「教学agent」，ID `ima_kb_Jc4VL0Jd`，创建者毛利小六郎，个人账号下可写入。
- 库内结构：
  - `D1交付物-教师侧/`（folder_7539230838378588）：用户已上传的 16 份 D1 交付物。
  - `核心资料/`（folder_7539244348215007）：提示词集、PRD、课程大纲草案、认证服务 API.md/README.md。
  - `认证审计/`（folder_7539248408315733）：认证服务脱敏登录审计记录。
- 新资料上传默认走「核心资料」文件夹或按用户指定归类；上传前先查库避免重复。

## ima 连接器操作要点

- 只连了 ima 个人版一个连接器，写操作直接用它，无需询问选边。
- 连接器**不支持创建知识库本体**，也不支持删除/移动/重命名条目；传错只能去 ima 客户端处理，故上传前务必确认范围。
- 本地文件入库三步：`create_media`（file_size 必须与实际字节完全一致）→ 用返回的预签名 URL HTTP PUT 上传（auth_headers 原样带：Content-Type/Content-Length/x-cos-acl）→ `add_knowledge` 入库。
- MIME 对照表**没有 zip**，禁止用 octet-stream 兜底；zip 类安装包无法上传，需改走其他渠道提示用户。
- 导入异步：刚 add_knowledge 后条目可能 media_state=1（解析中），属正常，稍后可查。

## 项目背景

- 目标：构建一个覆盖高校全角色的通用智能体，以教师侧 F1–F6 为起点，后续在同体上扩展多角色/多技能。
- 已创建 Agent 型专家「教学智助 teaching-hub」（已注册到专家中心），6 技能 + 参考资料打包，位于 `~/.workbuddy/plugins/marketplaces/my-experts/plugins/teaching-hub`。
- 第三个迭代交付：本地认证服务 `C:\Users\niubozheng\Desktop\高校智能辅助智能体\auth-service\`，Flask 跑在 127.0.0.1:8080，启动 `python run.py`。可替换适配层（mock/school），数据库无密码列、令牌只存哈希，按角色 F1-F6 权限拦截。文档见 API.md/README.md；18 单测 + 14 端到端全过。
