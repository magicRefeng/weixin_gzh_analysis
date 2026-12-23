---
schema_version: 1
article_uid: beautyarch:2026-12-22:3fe2d496
account: beautyarch
article_title: 业务中台 Agent 架构设计与落地实践
published_at: '2026-12-22T08:00:00+08:00'
source_url: https://mp.weixin.qq.com/s/PsE6NUObLjEnK1eZL3j2tg
article_path: accounts/beautyarch/articles/2026-12/2026-12-22-业务中台-agent-架构设计与落地实践-3fe2d496.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-23T10:44:00+08:00'
ingested_at: '2026-12-23T10:25:34+08:00'
analyzer: workbuddy-daily-auto
summary: 业务中台 Agent 的生产力来自工具/技能双层建模、结果外置与上下文压缩收敛，超限错误率降至 0.22%。
key_points:
- 中台能力拆成工具（标准化、权限在工具内判断、结果统一治理）与技能（写给模型看的业务操作手册），已完成 280 个业务工具、65 个业务技能。
- 技能按需加载并在读取子技能时动态注册工具；工具结果超过约 5 万字符/20 个 List 元素/100 个 Map key 即转 Parquet 外置，只回预览与 toolCallId。
- 上下文压缩从单次执行改为迭代收敛到阈值（≤3 次），并增加 token 压力门控：仅按消息条数会误压当前轮，造成反复重调工具的死循环。
- 主子智能体并行需整体设计两级信号量、单课题超时+级联取消、跨实例广播取消与单课题异常隔离。
- 上线后上下文超限错误率 8.0%→0.22%，复杂分析任务端到端时长 84.6→26.8 分钟（团队自述、非随机对照）。
claims:
- key: b1
  kind: practice
  statement: 业务中台 Agent 把能力拆成工具与技能两层：工具是可被运行时校验的标准化能力（权限在工具内判断、结果统一截断与外置、失败也作为结果回传），技能是写给模型看的业务操作手册（强制规则、可用工具、处理流程），接口调整只改工具、规则调整只改文档。
  evidence: 文章给出具体实现：工具用 @Tool/@ToolParam 注解声明名称与说明，数据权限在工具内按 user 过滤，长结果截断、大结果落对象存储只回引用，失败必须作为结果返回模型；技能是带 name/description 元信息的 Markdown（如 business_data_query 的强制规则：日期粒度优先、未指定部类不传参、同比环比先对齐窗口数）；据此划分边界：离开业务判断还有意义的能力进公共工具池，必须依附业务判断的写成技能规则，团队已沉淀 280 个业务工具、65 个业务技能。
  confidence: medium
  scope: 某业务中台团队基于 AgentScope Java 的生产实践（单一企业案例）
  relation: new
  targets: []
  note: ''
- key: b2
  kind: practice
  statement: 技能规模膨胀后应按需加载并动态注册工具：技能不一次性注入上下文，模型判断需要时才读取；读取子技能文件时运行时拦截该动作并动态注册其绑定工具，技能来源分平台组织、工程内置与个人空间三层且后加载覆盖先加载。
  evidence: 文章指出几十个技能全量注入会直接超过上下文窗口，因此采用渐进式加载与子技能动态注册两条机制：模型读价格管控类入口技能后，再读子技能文件时运行时拦截并注册对应工具，工具列表本身按需膨胀；技能来源分三层，个人技能可覆盖平台默认实现。
  confidence: medium
  scope: 该业务中台 Agent 的技能/工具装载机制
  relation: supports
  targets:
  - C-005
  note: 补充了企业业务 Agent 用渐进式技能加载与动态工具注册控制上下文规模的具体实现证据。
- key: b3
  kind: practice
  statement: 工具结果应作为上下文外的数据资产治理：超过约 5 万字符、20 个 List 元素、100 个 Map key 的结果转 Parquet 存对象存储，只返回截断预览、toolCallId 与回查提示，且截断必须统一发生在结果进入 Memory 与 Tracer 之前。
  evidence: 文章描述链路：原始 JSON→结构规范化（复杂 Map 打平为 K/V 再转 DuckDB STRUCT）→DuckDB 转 Parquet→上传对象存储→返回截断预览+toolCallId+回查提示；回查分三段：先 probe 了解字段结构，再用条件 SQL 或聚合缩小范围，用户要全部明细时由工具内部写 Excel 作为交付物；之所以只在框架外置结果可用回查，是避免误认普通分页提示；此前只截断 ToolResultBlock 会导致 Memory 仍存原文、Tracer 提前拿到大对象，所以处理点放在进入 Memory 和 Tracer 之前。
  confidence: medium
  scope: 业务中台 Agent 工具结果治理；阈值为该团队当前通用配置（约 5 万字符/20 List 元素/100 Map key）
  relation: new
  targets: []
  note: ''
- key: b4
  kind: conclusion
  statement: 上下文压缩需要从“执行一次动作”改为“迭代收敛到阈值”：首个成功策略即返回会出现压缩成功但上下文仍超窗口，应循环完整策略链直到低于阈值或达到最大迭代次数（默认 3 次）。
  evidence: 文章记录原实现按序执行 S1~S6、第一个成功即返回，日志显示压缩成功但下一次模型调用仍报 context length exceeded；示例为 120K tokens 被 S1 压到 100K 即 return，而阈值 96K；改为迭代后同一链跑两轮 120K→100K→70K 达标，最大迭代次数用于防止反复调 LLM 不收敛。
  confidence: medium
  scope: 该中台 Agent 基于 AgentScope Java AutoContextMemory 的生产化改造
  relation: new
  targets: []
  note: ''
- key: b5
  kind: conclusion
  statement: 当前轮的上下文压缩必须由 token 压力门控决定，而不是与历史压缩一样只看消息条数：仅按消息数触发会在 token 未超时压掉当前轮工具结果，使 Agent 反复重调同一批工具形成死循环。
  evidence: 文章举出现象：多轮历史会话中 Agent 刚调完取数工具就被 S5/S6 压掉当前轮消息，信息不够便重新调工具、又被压，循环往复；根因是 S5/S6 与 S1~S4 一样只看消息条数，例子为 msgCount=102≥100 但 tokenCount=50K<76K 并不需要压当前轮；改法是 token 也超阈值才允许压当前轮，否则只走 S1~S4 处理历史。文章同时给出阈值口径：maxToken×tokenRatio=96K 再扣除 compressionTokenReserve（示例 20K）得 76K，并把 ThinkingBlock、ToolUseBlock metadata 与非记忆部分开销纳入估算。
  confidence: medium
  scope: 该中台 Agent 的上下文压缩触发条件（ReAct 多轮工具调用场景）
  relation: new
  targets: []
  note: ''
- key: b6
  kind: data
  statement: 该业务中台 Agent 上下文治理上线后，上下文超限错误率由 8.0% 降至 0.22%；复杂分析任务端到端时长由 84.6 分钟降至 26.8 分钟。
  evidence: 文章给出两个统计窗口：上下文超限错误率 8.0%→0.22%，窗口 2026-05-20 至 06-20、日均模型调用约 7,885 次、模型 Qwen3.5-397B（128K 窗口）；复杂分析任务端到端时长 84.6→26.8 分钟，窗口 2026-09-21 至 10-16，优化前后各取 10 个运行最慢的同类复杂任务（排除失败与人工接管），模型 GLM-5.2（200K 窗口），典型任务用到近 300 个指标。
  confidence: medium
  scope: 该团队自述的两个统计窗口，模型版本与时间窗不同，非随机对照，排除项口径未知
  relation: new
  targets: []
  note: ''
- key: b7
  kind: practice
  statement: 复杂分析任务拆给子 Agent 并行时，难点在任务状态模型而非线程模型：需要两级信号量、单课题超时加用户级联取消与外层请求时限、跨控制面的广播取消，以及把异常隔离到单课题。
  evidence: 文章给出实现细节：虚拟线程后不再有线程池隐式限流，改用全局信号量与单用户信号量两层，超额课题排队，整组耗时约等于 ⌈课题数/单用户并发数⌉×单课题耗时+调度开销；取消覆盖排队中、装配中、已创建、已取消待调度四态，Controller 入口经广播由持有该组的实例执行；规定 future.cancel(true) 不等于任务停止；装配异常收回到单课题，避免 allOf 异常完成触发整组清理；子 Agent 有独立 ToolDataHolder、SkillBox、事件 Hook，工具箱排除继续 spawn 防递归，子会话用 sub_{groupId}_{N} 隔离。串行执行的三个瓶颈是耗时、主上下文被过程数据占满（实测单个分析环节 18 次工具调用后上下文直接超长）、任务互相干扰。
  confidence: medium
  scope: 该业务中台 Agent 的主子智能体协作实现（单一企业案例）
  relation: supports
  targets:
  - C-064
  note: 补充了“需要并行/上下文隔离才拆子 Agent”之后的生产实现证据：拆分带来的限流、超时、取消与异常隔离必须整体设计。
- key: b8
  kind: conclusion
  statement: 多租户 Agent 的用户文件资产可用对象存储 Key 前缀同时表达隔离与查询边界：路径为 agent/{user}/{sessionId}/{folder}/{fileName}，工具只接收相对路径，user 与 sessionId 由运行时注入，模型无法构造跨用户路径、无需额外 RBAC。
  evidence: 文章说明多机房多实例部署下本地磁盘不可依赖，选择内部 S3 兼容对象存储而非框架的 AbstractFilesystem/WorkspaceManager（1.x 只面向运行时目录与会话状态，2.x Shared store 面向运行时状态、Sandbox 面向不可信代码执行）；隔离与 prefix 查询用同一套编码：列某用户某会话用 agent/{user}/{sessionId}/，列某用户全部会话用 agent/{user}/；工具层封装成语义工具，前端只浏览预览不暴露原始 Key；相对路径加运行时拼接同时解决越权、审计与免维护 ACL。
  confidence: medium
  scope: 该中台多租户报告/Excel/图片等用户文件资产（不针对代码沙箱工作区）
  relation: new
  targets: []
  note: 与 C-001（EFS 面向 Agent 沙箱工作区需要 POSIX 语义）适用对象不同，不构成冲突。
claim_effects:
- key: b1
  relation: new
  claim_id: C-083
  targets: []
- key: b2
  relation: supports
  claim_id: null
  targets:
  - C-005
- key: b3
  relation: new
  claim_id: C-084
  targets: []
- key: b4
  relation: new
  claim_id: C-085
  targets: []
- key: b5
  relation: new
  claim_id: C-086
  targets: []
- key: b6
  relation: new
  claim_id: C-087
  targets: []
- key: b7
  relation: supports
  claim_id: null
  targets:
  - C-064
- key: b8
  relation: new
  claim_id: C-088
  targets: []
open_questions:
- 两组上线数据来自不同时间窗与不同模型版本（Qwen3.5-397B / GLM-5.2），压缩改造与并行化各自贡献多少无法拆分。
- 工具/技能双层边界在工具数继续增长后是否需要自动发现与去重，文中未给出机制。
- Hash 增量 offload 对更早的 legacy session 只是自然过期收敛，历史会话的迁移成本未量化。
---

## 文章速览

- **研究问题 / 背景**：业务中台已把商品、营销、库存、用户、价格、销售等域的能力（API、后台页面、规则引擎、看板）沉淀得比较完整，瓶颈变成“能力的使用方式”：一个经营问题跨三五个系统，取数、对口径、拼结论仍靠人工。继续加厚页面或堆流程编排绕不开两个约束——业务问题长尾且跨系统、非结构化；编排只能决定下一步做什么，判断不了信息是否充分。
- **方法与材料**：某中台团队基于 AgentScope Java 分层架构自建业务智能体，已沉淀 280 个业务工具、65 个业务技能，用 ReAct 运行时串联任务闭环，统一支撑 Web（AG-UI over SSE）、内部 IM、其他 Agent 委托、内部数据分析平台四类入口。文章按总体架构、能力建模、运行时、结果治理、上下文压缩、并行协作、多租户存储、两个工程问题、落地成效展开，属于单一团队的一手工程复盘。

## 核心观点与论证

1. **架构选择**：五层解耦（应用接入 / 智能体抽象 / 核心引擎 / 中台能力 / 基础设施），业务团队只做接入层与智能体抽象层，核心引擎复用为主、按生产问题扩展。三条原则是能力工具化、运行时与业务解耦、模型可替换（统一 OpenAI 兼容协议）。请求链路很短并贯通 Trace ID。
2. **工具与技能的边界**：工具回答“能做什么”，技能回答“什么时候做、按什么规则做”。工具内做权限与结果治理，失败结果必须回传；技能是带强制规则与流程的 Markdown。边界标准只有一句：离开某个业务判断后是否还有意义。作者认为能力变多后的三类问题是工具选错、技能触发词重叠、技能规则互相矛盾。
3. **上下文与结果治理**：技能用渐进式加载与子技能动态注册控制占用；工具结果超过阈值转为 Parquet 外置，模型只拿预览与引用，回查走 probe→SQL/聚合→Excel 三段，并要求截断在进入 Memory 与 Tracer 之前统一完成，避免三条链路看到不同数据。
4. **压缩的生产化**：框架自带 AutoContextMemory 只解决“会不会压缩”，不解决“压缩后能否稳定运行”。文章列出五处改造：迭代压缩到阈值、按 Round 划分边界（保护最近 1 个已完成轮次、每轮最多压 5 个 round）、Token 估算补全与阈值预留、当前轮 token 压力门控、offload 存储由单 key 全量覆写改为 UUID→field 的 Hash 增量写入（旧方案单 value 涨到 10 MB 以上，导致 session restore 变慢与跨机房异步双写失败）。
5. **并行协作**：把复杂报告拆给子 Agent 的收益在耗时、主上下文与故障隔离，代价是任务状态模型复杂化；需要两级信号量、新的超时语义、跨实例取消协议与单课题异常边界。作者强调 `future.cancel(true)` 不等于任务停止，取消必须作为协议设计。
6. **文件隔离**：用户文件不复用框架存储能力，直接以 S3 Key 前缀编码隔离，路径即权限与查询边界；运行时注入 user/sessionId 使模型无法越权。
7. **两个易低估问题**：流式工具调用参数可能截断、首分片携带多字段、工具名为空或失败未回写，需要防御性处理；连接生命周期与执行生命周期解耦，客户端断开不杀任务。

## 关键结论、数据与事实

- **规模**：280 个业务工具、65 个业务技能；对话可组合中台近 400 个指标；四类入口共用一套内核。
- **结果治理阈值**：通用约 5 万字符、20 个 List 元素、100 个 Map key；支持方法级覆盖；只有带 toolCallId 的框架外置结果可走 Parquet 回查。
- **压缩配置**：六级策略 S1~S6（S1/S4/S5/S6 调 LLM，S2/S3 不调）；迭代上限默认 3；每轮最多压缩 5 个 round、保护最近 1 个已完成轮次；阈值示例 128K×0.75=96K，再扣 20K reserve 得 76K。
- **并行**：整组耗时约 ⌈课题数/单用户并发数⌉×单课题耗时+调度开销；实测单分析环节 18 次工具调用后上下文超长；子会话 `sub_{groupId}_{N}`、追问 `{parent}:f:{n}`。
- **上线数据**：上下文超限错误率 8.0%→0.22%（2026-05-20~06-20，日均约 7,885 次调用，Qwen3.5-397B/128K）；复杂分析端到端 84.6→26.8 分钟（2026-09-21~10-16，前后各 10 个最慢同类任务，GLM-5.2/200K）。文章未给出样本量与显著性。

## 对团队 / 业务的启示

- **工具与技能分开是低风险起步方式**：先用 MCP/注解把能力封装成可校验工具，再把业务规则与流程写成技能文档，可以让“接口变化”和“规则变化”分别维护。前提是已有明确的权限与结果治理约定；若工具描述含糊、失败不回传，模型会卡在“有调用、无结果”。
- **把上下文治理当数据工程**：外部大结果（如明细表）应外置并给出受控回查协议，而不是只做截断；截断点必须选在 Memory 与 Tracer 之前，否则会留下“模型看到 A、会话存 B、监控记 C”的隐性不一致。落地前提是团队有对象存储与可回查的查询服务。
- **压缩要看指标是否正确**：压缩是否发生要看 token，而不是消息条数；当前轮的工具结果最贵，误压会导致重复调用。适合长任务、批量分析的 Agent；短对话场景直接上迭代压缩收益有限。
- **子 Agent 不是线程池问题**：拆分前先定义任务状态模型与取消/超时/异常边界，否则单个课题失败会拖垮整组；这是对既有“Multi-Agent 不应作为默认目标”结论的工程补充。
- **多租户文件隔离可以很轻**：以 Key 前缀编码归属并由运行时注入身份，适合报告、Excel、图片这类大文件；但它不提供 POSIX 语义，不适用于代码沙箱工作区。

## 局限、争议与待验证

- 全文是单一团队的自述案例，没有对照组与显著性检验；两个数据窗口的模型版本、窗口长度不同（Qwen3.5-397B vs GLM-5.2），无法拆分压缩改造与并行化各自的贡献。
- 文章开头与结尾含自家 AITutor 产品引导与“加我微信”二维码，属于该公众号固定尾部；正文为独立技术复盘，未发现商业合作或售卖标注。
- 技能边界、工具数量增长后的去重与发现机制未展开；offload Hash 改造只说明旧 session 自然过期收敛，迁移成本与双写一致性细节有限。
- 并行课题的失败回流只需主 Agent 接摘要，但主 Agent 如何校验子结论的证据完整性未给出机制。

## 关联阅读

- 同专题 C-005（上下文规模约束与按需读取）、C-062（按稳定性分层组织上下文）、C-064（Multi-Agent 拆分条件与结果契约）。
- 同专题 C-029（业务状态与运行状态分开）、C-031（Agent Runtime 核心是任务生命周期）、C-018（Agent in Sandbox 的生命周期问题）可对照本文的状态持久化与取消协议。
- 同专题 C-027/C-028（Codex Harness 的上下文、审批与恢复）与本文的 Hook 顺序、状态托管设计互为参照。
