# 项目长期约定 — 高校智能辅助智能体

## 资料/数据存储约定（用户明确要求，长期生效）

- **今后本项目的所有资料和数据都放在当前账号 ima 的「教学agent」共享知识库内**，不再散落本地。
- 共享库信息：名称「教学agent」，ID `ima_kb_Jc4VL0Jd`，创建者毛利小六郎，个人账号下可写入。
- 库内结构：
  - `D1交付物-教师侧/`（folder_7539230838378588）：原 16 份 D1 交付物已于 2026-12-18 14:49 全部迁入 00–05 分类目录，现为空目录待客户端删除。
  - `核心资料/`（folder_7539244348215007）：原 8 份已迁出 6 份；现仅剩 `认证服务-接口说明API.md`、`认证服务-部署与扩展说明README.md`（第三迭代已取消，待确认处置）。
  - `认证审计/`（folder_7539248408315733）：仅 1 份 `认证登录审计记录-2026-12-17.md`（待确认处置）。
  - 2026-12-18 按用户截图七分法整理：根目录标准 7 类 = `00_元数据规范`(9)、`01_政策通知`(2)、`02_教学资料`(4)、`03_文档模板库`(4)、`04_规则与SOP`(4)、`05_数据字典`(1)、`06_共享知识库`(0，原 06_敏感信息规则 于 15:35 按 Q1 改名，folder_id 不变)；命名规则「两位序号_中文名」，按知识类型分类。
  - 遗留待确认：旧目录 `D1交付物-教师侧`(空)、`核心资料`(2份已取消认证服务文档+新入 v1.7说明)、`认证审计`(1份审计记录) 尚无归属，连接器无删除工具需客户端处理。专家包目录名已于 v1.7 全部对齐实际名称（不再是待办）。
- 新资料上传默认走「核心资料」文件夹或按用户指定归类；上传前先查库避免重复。

## 共享分发与知识库挂载约定（2026-12-18 用户明确要求）

- 打包分享给其他用户时：**01–06 一律读取 ima 共享知识库「教学agent」**（只读、所有用户同一份）；**个人本地生成内容仍保存在本地 `knowledge-base/07_个人资料库/<user_id>/`**，不上传共享库、不随包分发。
- 挂载配置 `teaching-hub/config/knowledge_base.json`（v1.7 schema 1.1，含 7 目录实际名+folder_id、权威区清单、非草案过滤、统一降级话术、版本台账）；规范 `references/knowledge-base-structure.md` §1.1；总控铁律 16。
- 行为硬规则（v1.7）：共享库唯一事实源；权威区 00–05 只读、F1/F6 只召回 01_政策通知 原文、AI 草案不作依据；敏感规则（内部=是，管控锁）不展开；不可达统一话术"共享知识库暂不可用，请联系管理员"+退避重试、禁本地兜底；06 无服务端 confirm 校验时降级为导出/人工上传、不自动写库；版本台账可回溯。
- **打包前必做**：`package_expert.py` 不自动读分布排除清单，需手动移出运行时文件——`config/identity.json`（真实姓名李刚，备份在 `config-local/identity.local.json`）与 `runtime/`（备份在 `config-local/runtime-backup/`）。确保专家包 config 下只剩 `.example.json` + `knowledge_base.json` + README。已校验 v1.7 zip 24 文件零敏感项、无 runtime。

## ima 连接器操作要点

- 只连了 ima 个人版一个连接器，写操作直接用它，无需询问选边。
- 连接器**不支持创建知识库本体、不支持删除条目**；但**支持重命名文件夹/文件、移动文件（≤10 个/次，不支持移动文件夹）**——2026-12-18 实测 `rename_knowledge` 改 06 目录名成功。错传/重名副本只能去 ima 客户端删除，故上传前务必查重。
- 本地文件入库三步：`create_media`（file_size 必须与实际字节完全一致）→ 用返回的预签名 URL HTTP PUT 上传（auth_headers 原样带：Content-Type/Content-Length/x-cos-acl）→ `add_knowledge` 入库。
- MIME 对照表**没有 zip**，禁止用 octet-stream 兜底；zip 类安装包无法上传，需改走其他渠道提示用户。
- 导入异步：刚 add_knowledge 后条目可能 media_state=1（解析中），属正常，稍后可查。

## 项目背景

- 目标：构建一个覆盖高校全角色的通用智能体，以教师侧 F1–F6 为起点，后续在同体上扩展多角色/多技能。
- 已创建 Agent 型专家「教学智助 teaching-hub」（已注册到专家中心），当前 **v2.1.0**（迭代链：v1.2 CR-01~CR-06 → v1.3 共享分发挂载 → v1.4 取消第三迭代认证 → v1.7 知识库迁移 → v1.8 需求3鉴权 → v1.9 学生侧扩展 → v1.10 数据运营侧扩展 → v1.11 线上接口 → v1.12 文档美化 → v2.0 里程碑 → v2.0.1 学生成绩数据导入 → v2.1 问答来源展示）：**24 个技能** = F1–F6 + F19 + F20 + publish + profile-setup + identity-auth + 学生侧6技能(course-rule-qa/credit-graduation-check/process-guide/policy-version-compare/schedule-draft/study-plan) + 运营侧6技能(learning-analytics/quality-insight/consultation-stats/compliance-check/role-isolation/auto-eval) + **doc-beautify（Word/PPT/Excel 美化）**；位于 `~/.workbuddy/plugins/marketplaces/my-experts/plugins/teaching-hub`，zip 在 `data/teaching-hub.zip`（46 文件 316KB）。工作区目录已改英文：prompt/、require/、iteration/、data/。三处权限映射（主体1.4/脚本ROLE_PERMISSIONS/auth_state.example）**21项必须一致**：教师 F1–F6/F19/F20/publish + F13/F14/F16（本人课程），学生仅 F7–F12，管理员承接运营岗 F13–F18 全开（教师侧写操作仍关），publish 学生 403。认证态 schema **1.2**（新增 remote_id 供数据接口请求头、不回显；用户 id 优先服务端 id）：线上 `/auth` 响应 id/name/role（无 student_ref），学生 id（S2023001）即脱敏 student_ref，脚本用 id 前缀 T/A/S 与 role 交叉校验、不一致全关。**v1.11 默认线上服务 `http://43.142.121.126:8888`（v1.2，教学模拟演示服务），本地 userlogin 保留作测试替身，环境变量 USERLOGIN_BASE_URL 可切**；新增 `skills/identity-auth/scripts/data_client.py` 封装 9 个只读 GET（courses/enrollments/students/offerings/course-teachers/teachers/evaluations/assessments/users，X-User-Id 鉴权、学生 403、明文明细仅技能层聚合禁回显），F13/F14/F16 优先线上数据、CSV 降级声明来源，线上无选课规则/毕业条件/办理事项/政策版本对照接口（学生 F7–F10 仍用本地 CSV）。数据双通道=共享库语义口径+本机只读CSV（root=data/ 三子目录），草案只写会话级、禁写库；schema1.4 增 ops_data + teaching_api。运营侧铁律：只读辅助者、只提示不判定、口径分母分子、脱敏聚合、报告四段式草案标识不自动入库、D1–D7、越权双锁100%拦截；教师 F17 裁决 false（管理岗专属）。说明文档 `iteration/教学智助-v1.11-线上接口对接实施说明.md`；历史说明 `iteration/教学智助-v1.10-...`、`require/教学智助-v1.9-学生侧扩展-能力梳理与扩展规划.md`。运营侧提示词集随包 `references/ops-prompt-set.md`。
- **v1.12 文档美化（2026-12-21）**：新增 `skills/doc-beautify`（SKILL.md + `scripts/beautify.py` + `references/beautify-spec.md`）；生成/导出的 `.docx/.pptx/.xlsx` 交付前默认自动美化（输出 `<原名>_美化` 副本、保留原件，`--in-place` 原子替换）；**只调视觉参数**（Word 标题层级/1.5 倍行距/首行缩进/表头斑马纹/页脚页码；PPT 微软雅黑/行距/内容页强调线与页码/表格；Excel 表头边框/斑马纹/列宽自适应/冻结筛选/打印设置），**不改内容/数值/公式/引用/草案标识，不改模板 logo/封面/封底/母版/主题色/页序，模板缺失仍停止生成，不落库**；依赖 python-docx/pptx/openpyxl，缺依赖或文件损坏降级交付原文件不阻断。色板 `1F4E79/2E75B6/F2F6FB/BFC9D9`，标题微软雅黑、正文宋体 10.5pt。说明文档 `iteration/教学智助-v1.12-文档美化实施说明.md`。
- **v2.0 里程碑（2026-12-21）**：24 技能能力集升格为 2.0.0 大版本稳定基线，无功能增删；说明 `iteration/教学智助-v2.0-里程碑版本说明.md`。
- **v2.0.1 学生成绩数据导入（2026-12-22）**：读取 `data/学生课程成绩汇总.xlsx`（4 sheet：明细1421/学生60/课程12/成绩1421），规范化导入本机只读数据表 `data/教务系统/`：新增 `学生信息.csv`（student_id,major,grade,department,class_name，去姓名）、覆盖 `课程清单.csv`（12 行，credit 去“学分”、C004 容量留空）、覆盖 `学生选课记录.csv`（1421 行，正常1271/重修52/退课52/补考46，grade 空52 全为退课）；旧样例备份 `config-local/data-backup-20261222/`。**本地 student_id 统一为 S2023xxx**，与线上认证态 student_ref（S2023001）对齐——修复 F8/F11 恒降级（王同学 S2023001 在本地 26 条记录）；同步 userlogin 测试替身 users.csv 拟改 S2023001/S2023002（文件被残留 uvicorn 占用未写入，线上默认不受影响）。config student_data 增 学生信息.csv、join_key、data_source，铁律 18、course-rule-qa、credit-graduation-check、schedule-draft、knowledge-base-structure 5.0 口径同步；说明 `iteration/教学智助-v2.0.1-学生成绩数据导入说明.md`。线上 MySQL 已有同源数据（API 统计与 Excel 完全一致：1421/60/12、均分75.09、状态分布一致）；本机 MySQL 无对应库/凭据，未写。
- **v2.1 问答来源展示（2026-12-22）**：新增 `references/source-display-spec.md`（五条规则 SD-1~SD-5：文件全名+来源类型 / 直接相关片段≤120字或摘要标"摘要"≤60字 / 每条标"对应结论" / 多源按"直接性>专属性>权威层级>时效>完整度"排序且主要文件≤3份 / 未命中固定"未找到相关文件"+已检索范围+原下一步；服务异常仍用降级话术，两者不混）；改造 `agents/teaching-hub.md`（铁律 1/13、4.3 铁律 35、2.2 能力、输出契约、降级、资料索引）与 6 个问答技能（policy-qa/material-retrieval/course-rule-qa/credit-graduation-check/process-guide/policy-version-compare）+ notice-draft 政策引用段；只展开原"依据/依据来源"槽位，原字段顺序与 24 技能不增删；F13–F18 四段式不变；个人成绩/学号/姓名明细不进片段、内部资料与生成物不进政策来源；knowledge-base-structure v2.1 增 2.1 节；说明 `iteration/教学智助-v2.1-来源展示能力实施说明.md`；plugin 2.1.0、zip 46 文件 316KB，校验/注册/打包通过。
- **数据侧 P0 未完成**（16 项里的 14 份权威原文 + 03 统一模板归位）：源文件不在当前工作区需管理员按执行提示词上传/归位；数据就绪前不对外宣称迁移完成。
- 关键红线（v1.2）：原文引用块可核对；画像最小必要+告知同意+脱敏；PPT/Word 统一模板含 logo/封面/封底；F20 邮件阶段1仅草稿/复制、授权代发默认关闭；草案不入任何库，成品须教师 confirm_token + 去向二选一（未选默认个人资料库）；学生无 publish 权限直接 403；生成物不得作政策依据。
- 第三个迭代（本地认证服务 auth-service / 8080）**已按要求取消（2026-12-18 11:03）**：归档至 `_cancelled/third-iteration-auth-service\`（git 可恢复），不随包分发、不被调用。
- **v1.8 需求3鉴权（16:00 用户指令，覆盖接口文档"不参与门禁"原声明）**：新增 `identity-auth` 技能，对接独立轻量服务 `userlogin`（`POST 127.0.0.1:8000/auth`，FastAPI+CSV，无令牌/会话，不随包分发）。用户输入手机号+密码→服务端核验返回姓名+角色→`scripts/auth_client.py` 脱敏+角色映射→写 `config/auth_state.json`（唯一身份权限依据，不含手机号/密码/真名）。角色映射：教师全功能、管理员仅F1/F2只读+运维、学生全关、未知最小权限；模型不得放宽。凭据不落盘不回显；密码错与号不存在统一话术；服务不可达降级不放行。`config/identity.json` 降为认证后补充画像、禁提权；`profile-setup` 同步降级。confirm_token 与登录认证相互独立。打包排除 auth_state.json，仅带 example。
- 专家包保留全部其他功能：F1–F6、F19、F20、publish、画像采集、统一模板、原文核对、v1.3 共享挂载、v1.7 迁移规约；CR-05/06 confirm_token 继续保留。
