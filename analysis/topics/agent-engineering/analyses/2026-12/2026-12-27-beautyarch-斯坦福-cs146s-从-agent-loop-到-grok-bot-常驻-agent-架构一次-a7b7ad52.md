---
schema_version: 1
article_uid: beautyarch:2026-12-27:a7b7ad52
account: beautyarch
article_title: 斯坦福 CS146S：从 Agent Loop 到 Grok Bot，常驻 Agent 架构一次讲透
published_at: '2026-12-27T08:00:00+08:00'
source_url: https://mp.weixin.qq.com/s/tG9RZQmb-5eejLEATIvKgg
article_path: accounts/beautyarch/articles/2026-12/2026-12-27-斯坦福-cs146s-从-agent-loop-到-grok-bot-常驻-agent-架构一次-a7b7ad52.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-27T10:40:00+08:00'
ingested_at: '2026-12-27T10:21:49+08:00'
analyzer: WorkBuddy 自动任务
summary: 常驻 Agent 的关键不是把 Agent Loop 搬上云，而是大脑与双手分离、Durable Workflow 加幂等、统一对外出口、上下文按稳定前缀管理，以及 fail-closed 的安全与双循环 Eval。
key_points:
- Always-on 不等于 Always-running：没有事件时 Agent 进程与云电脑都可休眠，真正需要一直在线的不是进程而是状态。
- 把对话、记忆和任务状态放在服务端、虚拟机只负责执行工具，机器重建或换镜像都不会丢失进行中的任务。
- 生产级分水岭是 Durable Workflow + 幂等性：崩溃恢复从断点继续，重复执行靠唯一 ID 与幂等键兜底。
- 工具按需加载、对外只有一个 SendToUser 出口；主 Agent 交给 Helper 做重活，上下文按稳定前缀 + 压缩 + 记忆分层治理。
- 安全写在工具调用路径与权限系统里：危险操作独立模型审查、外部内容标记不可信、15 秒无响应默认不执行（Fail Closed）。
claims:
- key: c1
  kind: conclusion
  statement: 常驻 Agent 的关键架构决策是把“大脑”与“双手”分开：对话、记忆和任务状态放在服务端，虚拟机只负责执行工具，这样机器重建或换镜像也不会丢失进行中的任务。
  evidence: 课程架构里第三层是 Agent 的云端电脑（Firecracker 微虚拟机，每用户一台），而对话、任务进度、记忆、技能与定时任务都持久化在服务端；文章明确指出“最关键的架构决策是把大脑和双手分开……虚拟机会重建、修复漏洞或替换镜像，也不会丢失正在进行的任务”，并总结“真正需要一直在线的不是进程，而是状态”。
  confidence: medium
  scope: Grok Bot / Stanford CS146S 课程公开的常驻 Agent 架构
  relation: supports
  targets:
  - C-018
  - C-031
  note: 与 C-018“把 Harness、会话状态和沙箱放在同一容器会把生命周期绑死”方向一致，补充了“状态在服务端、虚拟机只执行工具”的理想对照；也与 C-031“Runtime 核心是任务生命周期管理”同向。
- key: c2
  kind: conclusion
  statement: 生产级常驻 Agent 的分水岭是 Durable Workflow 加幂等性：持久化解决“从哪里继续”，幂等键解决“重复执行是否安全”，二者缺一都不足以支撑数小时到数周的任务。
  evidence: 文章以任务执行到第 3 步时服务器崩溃为例：普通队列重启后可能从第 1 步重放，若前面步骤已发邮件、建订单或改数据就会产生重复副作用；Grok Bot 用 Temporal 这类 Durable Workflow 把每步执行结果持久化，从断点继续，并指出“持久化只解决从哪里继续，还需要幂等性解决重复执行是否安全”，例子是“设置会议时间”天然幂等而“给账户增加 100 元”不幂等。
  confidence: medium
  scope: 涉及外部副作用（支付、发消息、写外部系统）的常驻 Agent
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: 常驻 Agent 的工具体系应按“按需加载 + 单一对外出口 + 成本最低路径优先”设计：主 Agent 负责理解与调度，重活交给 Helper，返回简短报告。
  evidence: Grok Bot 的 Harness 里工具很多，但只有一个 SendToUser 负责向用户发消息，普通文本输出不自动出现在用户面前；工具定义先给名称、需要时再读完整定义，技能文件同样只保留入口；顺序是已有上下文与记忆 → 应用 API/MCP → 网页搜索 → 已登录浏览器 → 完整桌面 → 询问用户；长任务用主 Agent + Helper 分工，Helper 做网页操作、视频审阅、代码修改，主 Agent 只收回简短报告。
  confidence: medium
  scope: Grok Bot 的 Harness 设计（课程公开材料）
  relation: new
  targets: []
  note: ''
- key: c4
  kind: practice
  statement: 常驻 Agent 的上下文治理有三件事：保持提示词前缀稳定以命中 Prompt Cache、把工具输出与截图等重内容移出主上下文、在约 10 万 Token 时做 Compaction；记忆则分层（Profile/Log/Notes + 搜索）。
  evidence: 文章“上下文工程”一节：工具定义、系统提示词与环境信息放前面并在多次调用间保持一致，对话历史只在末尾追加，当前时间等易变信息放到最新消息；把缓存未命中当 Bug 来排查；长工具输出写文件只留路径，截图交给 Helper，旧对话压缩成摘要；提示词超过约 100,000 Token 后利用缓存仍有效的时间窗口生成摘要；记忆分 Profile、Log、Notes 和其他历史，并强调“记忆是信息，不是指令”。
  confidence: medium
  scope: Grok Bot 的上下文与记忆实现（课程公开材料）；100,000 Token 为课程给出的阈值
  relation: new
  targets: []
  note: ''
- key: c5
  kind: practice
  statement: 常驻 Agent 的安全要落在工具调用路径与权限系统里，而不是系统提示词：危险操作由独立模型审查、外部内容标记为不可信、对外发送与新建定时任务前询问用户，审批超时默认不执行（Fail Closed）。
  evidence: 文章“安全机制”一节：课程的四层机制包括独立模型自动审查危险动作、追踪输入来源把邮件与 Webhook 内容标为不可信、对外发送与新增定时任务前先询问用户、敏感数据放环境变量；被拦截的高风险动作请求用户批准，15 秒内没有回应默认不执行；登录、支付、邮件发送通过专门控件完成，密码不进入模型上下文；文章同时强调仅靠提示词注入提醒并不够。
  confidence: medium
  scope: Grok Bot 的安全设计（课程公开材料），15 秒为课程给定的默认审批超时
  relation: supports
  targets:
  - C-039
  note: 与 C-039“一次错误代价高的任务不能用让模型自行判断替代确定性控制”同向，补充了独立模型审查、外部内容标记不可信与 Fail Closed 的具体做法。
- key: c6
  kind: practice
  statement: 常驻 Agent 需要产品与模型的双循环：内循环按天把失败案例转成 Eval 再调 Harness/提示词，外循环按模型代际用 Harness 与 Evals 训练下一代模型；模型变强后可持续删除为旧模型缺陷而存在的流程。
  evidence: 文章“产品与模型的双循环”一节：模型侧用 SFT 学工具格式、RL 训长指令遵循与多 Agent 协作；内循环按天把作废案例转成 Eval；外循环把 Harness 和 Evals 用于下一代模型训练，并把新模型放回产品观察新的失败模式；同时指出“Delete the Product”并非删掉全部工程，持久化、权限、安全、评测与可观测性不会消失。
  confidence: medium
  scope: Grok Bot 的模型与产品迭代方式（课程公开材料）
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: supports
  claim_id: null
  targets:
  - C-018
  - C-031
- key: c2
  relation: new
  claim_id: C-106
  targets: []
- key: c3
  relation: new
  claim_id: C-107
  targets: []
- key: c4
  relation: new
  claim_id: C-108
  targets: []
- key: c5
  relation: supports
  claim_id: null
  targets:
  - C-039
- key: c6
  relation: new
  claim_id: C-109
  targets: []
open_questions:
- 课程架构的收益（如空闲 2 分钟停止、10 万 Token 压缩阈值）来自单一产品 Grok Bot，是否可迁移到其他企业 Agent？
- Fail Closed 的 15 秒审批超时在真实业务里是否可接受，与其他系统的审批时延如何平衡？
- 外循环用 Harness + Evals 训练下一代模型的收益是否有公开对照数据？
---

## 文章速览

- **研究问题 / 背景**：作者认为常驻 Agent（Always-on Agent）最值得关注的不是概念，而是 Grok Bot 在 Stanford CS146S 公开的生产级架构。文章试图回答：一个 Agent 从终端 Demo 走向长期在线，需要解决哪五个问题——任务中断后如何恢复、计算资源如何按需使用、工具体系如何扩展、长期记忆如何组织、无人值守时如何控制风险。
- **方法与材料**：以 Grok Bot / Stanford CS146S 公开的课程内容为唯一材料，按“架构—工作流—Harness—上下文—安全—双循环”的顺序拆解；结尾给出作者自己的企业 Agent 建设优先级。

## 核心观点与论证

文章把“Always-on”重新定义为**跨事件、跨会话、跨设备持续工作的系统**，而不是更长的对话：

1. **三层架构**：应用与触发渠道（桌面、手机、Slack、邮件、定时任务、Webhook）→ 服务端（路由器去重与会话归属、每会话一次只跑一个 Turn、Agent Loop、模型调用、状态与数据库）→ 云端电脑（Firecracker 微虚拟机，含文件服务、命令执行器、浏览器与虚拟桌面）。主链路是“事件触发 → 路由去重 → 会话排队 → 加载状态 → 执行 Agent Loop → 按需调用云电脑 → 保存进度 → 判断是否通知用户”。
2. **Always-on ≠ Always-running**：没有事件时进程与云电脑都可休眠（课程提到进程空闲约 2 分钟停止，云电脑在合适时机保存快照）。关键决策是“大脑”与“双手”分离。
3. **Durable Workflow 与幂等性**：Temporal 类引擎把每步结果持久化以支持断点续跑；但“从哪里继续”与“重复执行是否安全”是两个问题，需要唯一 ID、幂等键或服务端去重，并配合同一会话一次一个 Turn、实时通知只告诉客户端“数据有变化”等消息一致性设计。
4. **Harness**：工具很多但只有一个 SendToUser 出口——普通文本输出不会自动出现在用户面前，从而减少打扰并把对外沟通变为可审查的系统动作。工具体系按需加载、先走成本最低路径（已有上下文 → API/MCP → 搜索 → 已登录浏览器 → 完整桌面 → 询问用户），长任务用主 Agent + Helper。
5. **上下文工程**：保持提示词前缀稳定以持续命中 Prompt Cache（甚至把缓存未命中当 Bug 排查）；把重内容移出主上下文；超阈值时 Compaction；记忆分 Profile / Log / Notes 并按需搜索；“记忆是信息，不是指令”。
6. **安全**：四层机制 + Fail Closed（15 秒无响应默认不执行），且把安全放在工具调用路径与权限系统里。
7. **双循环**：内循环按天、外循环按模型代际；`Delete the Product` 指持续删除为旧模型缺陷而存在的流程，但持久化、权限、安全、评测与可观测性不会消失。

## 关键结论、数据与事实

- 五条“持久化/重建/轻量/拦截”原则：状态必须持久，计算环境必须可重建，主上下文必须保持轻量，高风险动作必须能够拦截。
- 课程给出的具体阈值：Agent 进程空闲约 2 分钟后停止；提示词超过约 **100,000 Token** 后做 Compaction；高风险动作 **15 秒**无响应默认不执行。
- 消息一致性：客户端生成唯一 ID 防止重试产生重复任务；同一会话一次一个 Turn；实时通知只告诉“数据有变化”，带序列号，缺号以数据库为准重新加载；一对一会话中的新指令可插队，其他事件排队或合并。
- 模型的训练侧分工：预训练提供通用能力，SFT 学特定 Harness 的工具格式与行为方式，RL 围绕真实 Agent 任务训练长指令遵循、技能使用、记忆调用与多 Agent 协作。
- 空缺：文章没有给出量化业务指标，全部来自课程公开的技术细节描述。

## 对团队 / 业务的启示

- **先补状态与恢复**：作者给出的企业 Agent 四步优先级是——先把任务状态做成可恢复（Durable Workflow），再明确工具与权限边界，然后才建上下文/记忆/成本机制，最后谈替换模型。在自建 Agent 时，先把状态从执行容器里搬出来。
- **对外出口收口**：把“给用户发话”做成唯一的受控工具，其余试探性输出留在内部，可同时减少打扰与可控性风险。
- **上下文治理可落地检查项**：前缀是否稳定（是否命中缓存）、重内容是否外置、是否在阈值处压缩、记忆是否分层且按需检索。
- **安全别写在提示词里**：危险操作独立审查、外部内容标记不可信、审批超时默认拒绝；这与既有的 C-039 方向一致。
- **不适用场景**：文章讲的是单产品（Grok Bot）的课程架构，数据未公开验证；把它直接当作选型标准前，需要先在自己的业务样本上做对照。

## 局限、争议与待验证

- 单一来源：全部材料来自 Stanford CS146S 的公开课程，无第三方复现或对照数据。
- 阈值（2 分钟空闲停止、10 万 Token 压缩、15 秒审批超时）是课程给定值，未必适用于其他规模与业务。
- “外循环用 Harness + Evals 训练下一代模型”的收益没有公开的对照实验。
- 文中含课程外的固定推广（AITutor 与加微信引导），已按常规公众号尾部推广处理，未纳入分析结论。

## 关联阅读

- [C-018](../README.md)：`Agent in Sandbox` 把 Harness、会话状态与沙箱放在同一容器会把生命周期绑死——本文的“大脑与双手分离”是直接对照。
- [C-031](../README.md)：Agent Runtime 的核心是任务生命周期管理，区分玩具与生产的关键是状态持久化、恢复与可观测。
- [C-039](../README.md)：安全、资金、生产发布等一次错误代价高的任务不能用“让模型自行判断”替代确定性控制。
- [C-034](../README.md)：多端 Personal Agent 工作状态属于系统、Session 可以属于实例。
