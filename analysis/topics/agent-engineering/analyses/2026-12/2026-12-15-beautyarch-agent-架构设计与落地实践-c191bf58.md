---
schema_version: 1
article_uid: beautyarch:2026-12-15:c191bf58
account: beautyarch
article_title: Agent 架构设计与落地实践
published_at: '2026-12-15T08:00:00+08:00'
source_url: https://mp.weixin.qq.com/s/BdAe4Ust3bFvqbmbdOM1GA
article_path: accounts/beautyarch/articles/2026-12/2026-12-15-agent-架构设计与落地实践-c191bf58.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-18T07:20:00+08:00'
ingested_at: '2026-12-18T06:46:22+08:00'
analyzer: workbuddy-daily-auto
summary: Agent 架构应分为接入、编排、能力、上下文、治理五层加 Trace/Eval 闭环：开放性判断交模型，确定性执行交程序，风险控制交治理。
key_points:
- Agent = Model + Harness：模型负责理解和判断，Harness 提供上下文、工具、任务状态、流程约束、安全与观测。
- 上下文按稳定性分层：System Prompt 放稳定规则，Skill 放可复用方法，Knowledge 放高频变化事实，Memory 放个体状态，File/State 放运行过程。
- Skill 文本驱动适合开放路径，Workflow 引擎驱动适合固定步骤与强管控；高风险审批必须由执行引擎阻断而非靠 Prompt。
- 默认单 Agent，只有上下文隔离、真正并行、独立角色/模型三类信号出现才拆 Sub-Agent，且必须定义结果契约。
- 生产治理三底线是状态可靠（任务 ID、幂等重试补偿、暂停恢复人工接管）、安全权限最小化与全链路 Trace；落地应先最小闭环再逐步加复杂度。
claims:
- key: c1
  kind: conclusion
  statement: 可落地的 Agent 架构可拆为接入、编排、能力、上下文、治理五层加 Trace/Eval 迭代闭环，核心分工是开放性判断交模型、确定性执行交程序、风险控制交治理系统。
  evidence: 文章以 Agent = Model + Harness 出发，指出模型不会天然知道企业权限边界，也不保证流程完整、数据一致与操作可审计；定义五层职责：接入层处理会话/身份/权限/任务入口，编排层决定由谁走什么路径，能力层沉淀 Skill/API/MCP/Script/CLI/Sandbox，上下文层管理 Prompt/Knowledge/Memory/File/State，治理层负责安全拦截、人工审批、全链路观测与效果评测。
  confidence: medium
  scope: 作者基于企业 Agent 落地经验归纳的方法论，未限定行业与模型
  relation: supports
  targets:
  - C-038
  note: 补充了按职责分层的系统化框架，支持治理从自然语言约束迁移到系统结构的判断。
- key: c2
  kind: practice
  statement: Agent 上下文应按稳定性分层：稳定规则放 System Prompt、可复用方法放 Skill、高频变化事实放 Knowledge、个体状态放 Memory、运行过程放 File 与 State，并遵守处理方法与事实动静分离。
  evidence: System Prompt 定义身份、目标、基础行为、工具入口与安全边界，当前任务与环境变化按轮追加以保持前缀稳定；Skill 将一类处理方法标准化，产品参数与最新制度留在 Knowledge，避免知识更新牵动 Skill；Memory 记录偏好、历史决策与未完成任务并需召回/更新/衰减/删除；任务进度、生成文件、审批状态进入 File 与 State，而非全部塞进 Memory。
  confidence: medium
  scope: 企业级 Agent 上下文与记忆设计
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: 编排层应按确定性程度选择 Skill 或 Workflow：步骤不可跳、分支有限可预定义、涉及人工审批时用引擎驱动的 Workflow；高风险操作的阻断必须由执行引擎完成，不能依赖“请先获得用户确认”的提示词。
  evidence: 文章对比 Skill 文本驱动（模型可现场选择步骤与顺序，适合开放任务）与 Workflow 引擎驱动（节点顺序、分支条件、暂停状态有明确约束，适合固定步骤与强管控），称 Workflow 不是简化版 Agent、Skill 也不是自然语言写的 Workflow；涉及资金、生产配置、权限变更等高风险操作时，审批必须由执行引擎阻断；路由中权限、租户、任务类型等明确条件应先走规则，仅模糊意图交模型判断。
  confidence: medium
  scope: 企业 Agent 流程编排与高风险操作场景
  relation: supports
  targets:
  - C-039
  note: 补充了 Skill/Workflow 判别三问与高风险审批必须由执行引擎阻断的实践，支持硬边界不能只靠自然语言规则。
- key: c4
  kind: viewpoint
  statement: 能力层工具选型应按复用范围而非概念新旧：单个 Agent 使用的成熟 API 直接接入即可，多个 Agent 需要统一发现/描述/授权时才值得上 MCP；Skill 私有脚本在多个 Skill 复用时再沉淀为共享 CLI。
  evidence: 文章指出 API、MCP、Script、CLI 没有绝对先进落后：企业已有成熟 API 且只给一个 Agent 用，直接接入通常更简单；多个 Agent 都要调用同一能力并希望统一发现描述授权，MCP 价值才体现；Script 适合 Skill 私有执行，多个 Skill 反复调用再沉淀共享 CLI；没有沙箱和文件系统的环境不能照搬该方案。工具架构不是协议越多越好，而是复用边界越清楚越好。
  confidence: medium
  scope: 企业 Agent 工具与 MCP 选型
  relation: new
  targets: []
  note: ''
- key: c5
  kind: conclusion
  statement: Multi-Agent 不应作为架构先进性的默认目标：只有需要上下文隔离、真正并行或独立角色/不同模型三类信号出现时才拆分，且 Sub-Agent 必须返回结论、证据、状态与失败原因的结果契约，而不是把完整执行过程倒回主上下文。
  evidence: 文章指出 Agent 数量增加会带来上下文割裂、状态同步、结果合并与成本控制问题：步骤高度耦合时单 Agent 加多 Skill 更连贯；子任务翻大量文件日志而主 Agent 只关心结论适合 Sub-Agent；串行任务强拆只增通信成本；生成与评审、方案与反方、代码与测试等独立角色可用 Multi-Agent；拆分后必须定义结果契约。以财报分析为例，仅两三份财报时单 Agent 已足够。
  confidence: medium
  scope: 企业 Agent 协同架构设计
  relation: new
  targets: []
  note: ''
- key: c6
  kind: practice
  statement: 生产 Agent 治理需补齐三条底线：每次任务有任务 ID 与运行状态并支持幂等/重试/超时/补偿与暂停恢复人工接管，工具权限按任务最小化开放并以沙箱白名单与执行系统拦截高风险操作，用完整 Trace 串联模型输入输出、Prompt 版本、工具参数、Workflow 节点、Sub-Agent 与成本。
  evidence: 文章强调不能把一次模型调用当作整个任务生命周期；关键操作需防模型重复调用工具造成重复写入；安全控制不能只存在于 System Prompt；Trace 应覆盖模型输入输出、Prompt 版本、工具参数与结果、Workflow 节点、Sub-Agent 调用、耗时成本并按权限处理敏感信息，否则出问题只能反复改 Prompt 碰运气。
  confidence: medium
  scope: Agent 生产化治理与可观测
  relation: supports
  targets:
  - C-031
  note: 补充了治理层三条底线的具体清单，支持 Agent Runtime 核心是任务生命周期管理的结论。
- key: c7
  kind: practice
  statement: 架构选型最终要由评测闭环验证：区分工程行为验证与端到端效果评测，对照实验固定任务、数据、模型和预算并每次只改一个变量；模型升级后应先移除过时代偿再补兜底并用同一评测集确认，自进化改动需有假设、评测、门禁与回滚。
  evidence: 文章区分验证（Skill 是否触发、Workflow 分支是否可达、审批是否阻断）与评测（任务完成率、结果准确率、人工接管率、P95 延迟、单次任务成本）；比较架构应保持任务、数据、模型、预算一致且只调一个关键变量；为旧模型加的提示词约束/额外校验/分轮执行可能在换模型后成为负担；自进化不应让 AI 随意改生产系统，每次修改都有假设、评测、门禁、回滚。
  confidence: medium
  scope: 企业 Agent 架构评估与演进流程
  relation: supports
  targets:
  - C-023
  note: 补充了架构对照实验的控制变量原则与模型升级后移除过时代偿的演进流程。
claim_effects:
- key: c1
  relation: supports
  claim_id: null
  targets:
  - C-038
- key: c2
  relation: new
  claim_id: C-062
  targets: []
- key: c3
  relation: supports
  claim_id: null
  targets:
  - C-039
- key: c4
  relation: new
  claim_id: C-063
  targets: []
- key: c5
  relation: new
  claim_id: C-064
  targets: []
- key: c6
  relation: supports
  claim_id: null
  targets:
  - C-031
- key: c7
  relation: supports
  claim_id: null
  targets:
  - C-023
open_questions:
- 五层一闭环是作者方法论总结，缺少跨团队量化对照；各层独立平台化是否值得，文中只给出职责边界与落地顺序建议。
- 模型升级后“先移除过时代偿再补兜底”的通用流程如何量化收益、由谁维护评测集，仍需实践验证。
---

## 文章速览

- **研究问题 / 背景**：Agent 项目 Demo 容易上线难：业务知识变了改 Prompt、Skill 还是知识库？流程完整性谁保证？多 Agent 为何效果反而下降？模型升级后旧提示词与校验规则还要不要保留？
- **方法与材料**：玄姐（玄姐聊AGI）的企业 Agent 架构方法论文章，以“五层一闭环”框架组织接入、编排、能力、上下文、治理与 Trace/Eval 闭环，并用财报分析 Agent 举例说明落地方式；无量化实验数据。

## 核心观点与论证

文章先把业界常用公式 “Agent = Model + Harness” 补完整：Model 决定能想到什么，Harness 决定能做成什么；模型负责理解、拆解与选工具，但权限边界、流程完整、数据一致与操作可审计必须由 Harness 提供。由此引出五层架构，并强调设计目标不是堆组件，而是让不同性质的问题各归其位。

随后逐层给出设计原则：上下文层按信息稳定性决定放 Prompt、Skill、Knowledge、Memory 还是 File/State，核心是动静分离；编排层按路径开放性与步骤确定性选择 Skill 或 Workflow，高风险审批必须由引擎阻断；能力层按复用范围选择 API/MCP/Script/CLI；协同层默认单 Agent，按上下文隔离、并行、独立角色三类信号拆 Sub-Agent 并定义结果契约；治理层补齐状态可靠、安全权限与观测审计三条底线；最后用评测闭环和模型升级后的再适配收束方法论，并在结语给出“先最小闭环再增加复杂度”的落地顺序。

## 关键结论、数据与事实

- **五层职责**：接入层统一会话/身份/权限/任务入口；编排层决定执行者与路径；能力层沉淀 Skill/API/MCP/Script/CLI/Sandbox；上下文层管理 Prompt/Knowledge/Memory/文件/任务状态；治理层提供安全拦截、人工审批、观测与评测。
- **上下文分层**：Prompt 管稳定规则并前置以利缓存；Skill 管可复用方法，Knowledge 管事实，避免知识变化反复改 Skill；Memory 管个体状态并需衰减删除；File/State 管任务进度、产物与审批。
- **编排判别**：步骤不可跳过、分支有限可预定义、涉及人工审批阻断恢复——三问多为“是”选 Workflow，否则选 Skill；混合架构常更合理；权限/租户/任务类型先走规则。
- **协同与治理**：单 Agent 默认；Sub-Agent 适用三信号；结果契约返回结论、证据、状态、失败原因；任务需任务 ID、幂等重试超时补偿、暂停恢复与人工接管；Trace 串起全部执行证据。
- **落地顺序与示例**：单 Agent+必要工具+清晰上下文跑通闭环并建立 Trace/Eval，再依次按需引入 Workflow、Skill、Sub-Agent、MCP；财报分析示例展示五层如何分工，并提醒两三份财报不必引入多 Agent。

## 对团队 / 业务的启示

1. **先画职责边界再看组件选型**：团队可用五层清单审查现有 Agent 项目，确认权限/审批、流程约束、运行状态与 Trace 是否有明确归属，而不是都塞进 Prompt。
2. **上下文治理按“变化频率”分工**：把高频变化的事实从 Skill/Prompt 挪到知识库，把任务过程从 Memory 挪到 File/State，能降低更新成本与行为波动。
3. **确定性流程与高风险审批不要交给模型自觉**：用 Workflow 引擎和权限/沙箱/审批系统兜底，模型只负责理解意图与选择方法。
4. **克制使用 Multi-Agent**：先判断是否存在上下文隔离、真并行或独立角色需求；拆分时用结构化结果契约控制回传体积，避免把完整轨迹倒回主上下文。
5. **评测与演进做成制度**：对照实验一次只改一个变量；模型升级后先删为旧模型打的补丁再补新兜底，用同一评测集确认收益；自进化必须带门禁与回滚。

## 局限、争议与待验证

- 文章为方法论与个人经验总结，未提供实验数据或对照案例，五层划分与“一闭环”的边界仍需在不同团队验证。
- 财报分析示例为假设场景，未给出实际搭建、成本与效果数据；“每个固定环节都交给 Workflow”是否会造成流程膨胀也未讨论。
- 模型升级后移除过时代偿的顺序（先删后补）合理但缺少可操作判据与风险控制细节，如何判断哪些提示词/校验是旧模型补丁仍需团队自建评测。
- 原文夹带 AITutor 与扫码推广段落，已按广告过滤规则剔除，仅保留技术正文。

## 关联阅读

与 [Agent 工程化与上下文工程](../README.md) 中 C-031（Agent Runtime 核心是任务生命周期）、C-038（治理向系统结构迁移）、C-039（提示词减法的边界）、C-023（评测工程化闭环）相关；可与 C-033/C-034（Personal Agent 架构与多端状态）及 C-029（运行状态与业务状态分离）互参。
