---
schema_version: 1
article_uid: beautyarch:2026-12-31:6707d86b
account: beautyarch
article_title: Agent Harness：底层机制、核心架构与工程实现
published_at: '2026-12-31T08:00:00+08:00'
source_url: https://mp.weixin.qq.com/s/tgYgD9TCyLpVKZQfKvQlVw
article_path: accounts/beautyarch/articles/2026-12/2026-12-31-agent-harness-底层机制-核心架构与工程实现-6707d86b.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2027-01-01T10:55:00+08:00'
ingested_at: '2027-01-01T10:16:26+08:00'
analyzer: WorkBuddy 自动任务
summary: 从零实现 Agent 表明核心循环并不复杂，生产可用性取决于 Session 状态、工具治理、上下文压缩、MCP 接入与 SubAgent 委派构成的 Harness 工程体系。
key_points:
- Agent = LLM + Agent Loop + Tools + Context + State；Agent Loop 只是执行核心，Harness 是支撑持续运行的工程基础设施。
- Session 以事件追加日志持久化并重放为 Messages，恢复时要识别未完成工具调用并把异常中断的 Turn 标记取消。
- 工具层需从静态数组升级为插件容器、工具注册表、审批与执行 Pipeline；模型只提出调用请求，执行权留在 Runtime。
- 工具错误可回传模型自纠，但权限违规与系统故障仍需审计控制；MCP 只标准化工具发现与调用，不解决权限、安全与审批。
- SubAgent 以独立上下文实现主从式任务委派和上下文隔离，不等同于具备协商、共享状态与冲突仲裁的完整 Multi-Agent 协作。
claims:
- key: c1
  kind: conclusion
  statement: Agent Loop 只是执行核心，Agent Harness 才是连接模型、工具、上下文、状态与权限恢复的工程基础设施；模型决定思考上限，Harness 决定 Agent 在真实环境中能做什么以及能否可靠完成任务。
  evidence: 文章第一节给出 Agent = LLM + Agent Loop + Tools + Context + State 与各要素分工；第十二节整理七层 Harness 结构后强调“Agent Loop 只是 Agent 的执行核心，而 Harness 是支撑 Agent 持续运行的工程基础设施，两者不能混为一谈”；第十四节称“模型决定 Agent 能够思考到什么程度。Harness 决定 Agent 能够在真实环境中做什么、如何做，以及能否可靠地完成任务”。
  confidence: medium
  scope: 从零构建的最小 Agent Harness 教学实现；一般性架构判断
  relation: supports
  targets:
  - C-027
  note: 补充从一次 LLM 请求逐层实现的论证与七层分层视角，佐证 Harness 负责受控工作流程而非仅再调一次模型。
- key: c2
  kind: practice
  statement: Agent Session 可用事件追加日志（如 JSONL）持久化并在重启时重放为 Messages；恢复时必须识别未完成的工具调用，将异常中断的 Turn 标记为取消，避免不完整执行历史直接成为有效上下文。
  evidence: 文章第六节描述 Session 持久化：每发生重要事件向文件末尾追加一行 JSON（user_message/assistant_message/tool_result 等），重启后读取文件转换为 Messages；并专门指出进程在并行工具调用未全部完成时退出会留下不完整记录，恢复时需检查未完成工具调用、将异常中断的 Turn 标记取消，防止工具调用与结果不匹配。
  confidence: medium
  scope: 从零实现的 Agent 会话持久化与恢复；未覆盖幂等重放与外部副作用
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: 工具数量增长后应把静态工具数组升级为插件容器、工具注册表、审批与执行 Pipeline：统一工具名称检查、参数 Schema 校验、超时、异常处理和人工审批，模型只提出调用请求，真正执行权留在 Runtime。
  evidence: 文章第七节列出工具数组膨胀问题（重名、非法参数、依赖、超时、人工审批、失败处理），随后拆成 Plugin Container（插件注册与依赖检查/排序）、Tool Registry（名称映射、JSON 解析、Schema 校验、执行、超时、异常）、Approval（公开查询自动执行、敏感读取检查权限、修改/删除需人工确认）与 Tool Pipeline（lookup/parse/validate/approval/timeout 分步组合）。
  confidence: medium
  scope: 从零构建的 Agent Harness 工具治理层；非生产框架基准
  relation: new
  targets: []
  note: ''
- key: c4
  kind: practice
  statement: 可恢复的工具错误可转成 Tool Result 回传模型由其自纠，但权限违规、系统级故障等异常不能简单吞给模型，仍需保留错误处理与审计机制。
  evidence: 文章 7.2 节指出工具执行失败时可将错误信息作为 Tool Result 返回给模型，让其重新判断参数或其他工具；紧接着提醒“工具错误可以反馈给模型，并不代表所有异常都应该被吞掉。对于系统级故障、权限违规等情况，仍然需要保留相应的错误处理和审计机制”。
  confidence: medium
  scope: Agent 工具调用的错误处理边界；通用原则
  relation: supports
  targets:
  - C-096
  note: 补充“可恢复错误回传、不可恢复异常审计/控制”的边界条件，为既有工具错误回传实践补上例外。
- key: c5
  kind: conclusion
  statement: MCP 通过标准化工具发现与调用把外部工具能力与 Agent 解耦，但它只解决能力接入和通信标准化，不自动解决工具权限、数据安全与执行审批，这些仍须由 Agent Harness 与外围治理负责。
  evidence: 文章第十节说明 MCP 的价值是让 Agent 通过统一协议发现和调用外部 MCP Server 的工具，把工具能力与 Agent 解耦；随后明确“MCP 解决的是能力接入和通信标准化问题，并不自动解决工具权限、数据安全和执行审批问题。这些仍然需要由 Agent Harness 和外围治理体系负责”。
  confidence: medium
  scope: MCP 接入外部工具的最小实现；企业治理视角
  relation: supports
  targets:
  - C-006
  note: 从 MCP 实现角度补充开放协议的能力边界：只标准化发现/调用，权限、安全与审批仍需 Harness 承担。
- key: c6
  kind: viewpoint
  statement: SubAgent 是主 Agent 的特殊工具与上下文隔离机制：拥有独立 Session、System Prompt、Tool Registry 与 Agent Loop，不自动继承主历史，只返回结果；它更接近主从式任务委派，不等同于具备角色协商、共享状态与冲突仲裁的完整 Multi-Agent 协作。
  evidence: 文章第十一节把 SubAgent 封装成主 Agent 的一个特殊工具，主 Agent 调用后 SubAgent 在独立上下文执行并返回结果；因拥有独立 Session/System Prompt/Tool Registry/Agent Loop 而不自动继承主历史，内部多轮推理不进入主上下文；11.3 明确它“并不意味着已经实现了完整的 Multi-Agent 协作系统”，更接近主从式委派，完整多智能体还涉及角色协商、任务依赖、共享状态、消息通信、冲突处理和结果仲裁。
  confidence: medium
  scope: Agent Harness 的 SubAgent 实现机制；不等同于对 Multi-Agent 拆分收益的实证评估
  relation: new
  targets: []
  note: ''
- key: c7
  kind: practice
  statement: 从零构建的 Agent Harness 可分为模型交互、执行控制、上下文管理、状态管理、工具治理、扩展接入与协作执行七层，分别处理模型交互、决策执行反馈、上下文管理、状态持久化恢复、工具治理、外部系统接入与任务委派。
  evidence: 文章第十二节把逐步增加的能力整理为分层表：模型交互层（LLM API、Streaming）、执行控制层（Agent Loop、Tool Calling）、上下文管理层（Messages、Compaction）、状态管理层（Session、Event Log）、工具治理层（Registry、Plugin、Approval、Pipeline）、扩展接入层（MCP、Protocol）、协作执行层（SubAgent），并逐层列出核心组件与解决的问题。
  confidence: medium
  scope: 文章教学性最小实现总结出的 Agent Harness 分层结构；非唯一标准架构
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: supports
  claim_id: null
  targets:
  - C-027
- key: c2
  relation: new
  claim_id: C-124
  targets: []
- key: c3
  relation: new
  claim_id: C-125
  targets: []
- key: c4
  relation: supports
  claim_id: null
  targets:
  - C-096
- key: c5
  relation: supports
  claim_id: null
  targets:
  - C-006
- key: c6
  relation: new
  claim_id: C-126
  targets: []
- key: c7
  relation: new
  claim_id: C-127
  targets: []
open_questions:
- 文章为教学性最小实现，未给出生产环境性能、失败率、成本或安全评测数据。
- 事件日志恢复时如何精确判定“未完成工具调用”与幂等重放副作用，文章只给出标记取消的原则。
- 工具注册表/Pipeline/审批分层在真实企业权限体系与多租户下的落地方式仍需验证。
---

## 文章速览

- **研究问题 / 背景**：面对 Agent Loop、Tool Calling、MCP、SubAgent、Context Compaction、Session 等概念，作者认为只停留在名词容易“似懂非懂”，于是尝试从一次最简单的 LLM HTTP 请求出发，逐层实现一个最小 Agent Harness，回答 Agent 如何运行、模型如何调用工具、结果如何回传、会话如何记忆与恢复、上下文如何压缩、MCP 如何接入、SubAgent 如何委派。
- **方法与材料**：文章是一篇从零实现的工程教程，按“最小对话与流式输出→多轮上下文与中断→Tool Calling→Agent Loop→Session 持久化→Tool Registry/Plugin/Approval/Pipeline→对外协议→Context Compaction→MCP→SubAgent→Harness 分层”十步递进，代码示例为 JavaScript/TypeScript 风格，并配架构示意图与分层表。作者定位为教学性最小实现，不追求一次性做成生产级 Agent 框架。

## 核心观点与论证

文章的论证主线是“先拆小，再逐层补工程约束”：

1. **模型不是 Agent 的全部**：LLM 只是推理服务，给上下文产输出；真正执行任务的 Agent 至少还要能生成行动、选择与调用工具、获取并回传结果、决定继续或结束、管理状态与上下文、控制工具权限与异常。作者给出公式 Agent = LLM + Agent Loop + Tools + Context + State，并把负责组织这些能力的工程基础设施称为 Agent Harness。
2. **多轮记忆是系统重新提供上下文**：模型不会自动记住上一轮，真正原因是程序把历史 Messages 再次发送给模型；流式输出要处理网络分片与 SSE 事件边界，且可中断；Session 包含多个 Turn，取消一个 Turn 不应销毁整个 Session。
3. **工具调用是模型提议、运行时执行**：工具定义只是告诉模型有什么工具与参数，模型返回结构化 Tool Call 请求，真正查找实现并执行的是 Agent Runtime；结果以带 `tool_call_id` 的 `tool` 消息写回 Messages，模型再据此推理。这为权限控制与审批奠定基础。
4. **Agent Loop 需要终止与并行边界**：循环在模型不再调用工具时结束，必须设置最大轮数防止无限调用与成本失控；互不依赖的工具调用可并行，有依赖则需编排。
5. **工程能力围绕状态、工具、上下文与扩展逐层补齐**：Session 用事件追加日志持久化并处理未完成调用；工具层从静态数组升级为插件容器、注册表、审批与 Pipeline；对外协议把输入输出标准化使 Agent 服务化；Context Compaction 用阈值与保留预算把旧历史摘要化，同时保持工具调用与结果配对；MCP 把外部工具接入标准化；SubAgent 以独立上下文做任务委派。
6. **结论**：Agent 的核心骨架很简单（模型接口、上下文、工具定义、执行循环），但进入企业业务环境后，上下文管理、状态持久化、任务恢复、工具治理、权限控制、外部接入、任务委派、可追踪可评测等问题都不是单靠提升模型能力能解决的，必须由 Harness 工程体系支撑；模型越强，Harness 的工程价值越突出。

## 关键结论、数据与事实

- **公式与分工**：Agent = LLM + Agent Loop + Tools + Context + State；LLM 是决策引擎、Tools 是外部能力、Agent Loop 是执行循环、Context 是决策信息、State 是运行状态、Harness 是连接与管理这些能力的工程系统。
- **最小可运行 Agent**：LLM + Tools + Agent Loop；最小交互是“用户请求 → 模型决策 → Tool Call → 工具执行 → Tool Result → 模型再推理 → 最终回答”。
- **Session 与 Turn**：Session 是持续存在的会话，Turn 是其中一次具体交互/任务执行；取消某个 Turn 不应销毁 Session；Session 可用 JSONL 事件追加日志恢复，恢复时须处理未完成工具调用、将异常中断的 Turn 标记取消。
- **工具治理四件套**：Plugin Container（插件注册与依赖检查/排序）、Tool Registry（名称映射、参数解析与 Schema 校验、执行、超时、异常）、Approval（按风险决定自动执行/权限检查/人工确认/严格审批）、Tool Pipeline（lookup/parse/validate/approval/timeout 分步可扩展）。
- **关键原则**：模型提出工具调用请求，真正执行权在 Agent Runtime；工具错误可回传模型自纠，但权限违规、系统故障仍需审计与错误处理。
- **上下文压缩**：设置触发阈值与保留预算；压缩时保留 System Prompt 与最近重要对话，将较早历史摘要化；摘要需保留用户目标、已完成工作、重要决策、未解决问题，且不能拆断工具调用与结果的配对。
- **MCP 的边界**：MCP 提供标准化工具发现/调用与通信，把外部工具能力与 Agent 解耦；但不自动解决权限、数据安全与执行审批，这些仍属 Harness 与外围治理。
- **SubAgent 与 Multi-Agent 区别**：SubAgent 拥有独立 Session、System Prompt、Tool Registry、Agent Loop 与执行上下文，不自动继承主历史，只返回结果；更接近主从式委派，完整的 Multi-Agent 还涉及角色协商、任务依赖、共享状态、消息通信、冲突处理与结果仲裁。
- **七层 Harness 结构**：模型交互层、执行控制层、上下文管理层、状态管理层、工具治理层、扩展接入层、协作执行层。

## 对团队 / 业务的启示

1. **把“模型能力”与“运行底座”分开建设**：如果团队把 Agent 效果完全寄望于模型升级，容易忽略上下文、状态、工具治理与权限审批的缺口；从零实现一遍最小 Harness 有助于建立共同语言，明确每个模块解决什么问题。
2. **从第一天就把执行权放在 Runtime**：工具调用的真实执行、参数校验、超时、审批放在 Runtime/Registry/Pipeline，而不是让模型直接操作外部系统；这样可以按工具风险分级审批，也为审计与回滚留出入口。
3. **会话恢复要当一等公民**：用事件日志持久化、准备恢复校验，特别处理中断的 Turn 与未完成工具调用；若进一步对接有外部副作用的工具，还需幂等键与去重（参见本专题 C-106），否则“恢复上下文”可能变成“重复执行”。
4. **上下文压缩要保结构而非只压字数**：摘要需保留目标、决策、已完成与未解决问题，并维护 tool_call 与 tool_result 的配对；不要为了省 Token 把正在进行中的工具链拆断。
5. **MCP 不是治理的替代品**：接入 MCP 可以降低外部工具适配成本，但权限、数据安全、审批与审计仍要在 Harness 层实现；评估 MCP 时应同时评估治理缺口。
6. **SubAgent 先作为上下文隔离工具**：把大量翻文件/日志的子任务放进独立上下文、只回传结果，可以减少主上下文膨胀；但不要因为用了 SubAgent 就宣称具备完整多智能体协作，后者需要额外的状态同步、冲突仲裁与结果契约。

## 局限、争议与待验证

- 文章是教学性最小实现，代码为示意片段，未提供性能、成本、失败率、安全或评测数据；不能直接作为生产级框架选型依据。
- Session 恢复只给出“识别未完成工具调用并标记取消”的原则，未展开外部副作用幂等、并发写入、日志压缩与多租户隔离等生产问题。
- 七层分层与各模块边界是作者为教学整理的结构，并非唯一标准；不同框架可能合并或拆分层次。
- 工具错误回传、MCP 治理边界、SubAgent 上下文隔离等结论属于工程原则，具体效果依赖实现与模型；与账本中关于多 Agent 拆分的争议（C-064/C-115）相关，但本文未提供实证数据，不参与该争议裁决。
- 文章开头与结尾含 AITutor 课程推广与扫码入口，公众号正文后附“加我微信”等引流信息；但主体是完整的技术实现教程，推广仅位于首尾，不属于以课程/商品售卖或扫码转化为主要目的的广告内容。

## 关联阅读

- c1 补充 C-027（Harness 是受控工作流程）；c4 补充 C-096（工具错误回传的自纠边界）；c5 补充 C-006（开放协议不足以支撑企业协作）。
- 上下文压缩与工具调用配对可与 C-085/C-086/C-095/C-108 互参；Session 持久化与恢复可与 C-030/C-031/C-106 互参；MCP 选型可与 C-063 互参。
- 本文 c2、c3、c6、c7 为新增实践/观点，未触发替代或冲突关系。
