<!-- AUTO-GENERATED: 由 scripts/repo.py rebuild 生成，请勿手工编辑；更新方式见 docs/workflow.md。 -->
# AI Coding 工程化与度量 · 专题学习汇总

> 最后更新：2026-12-16 00:07 ｜ 分析文章：12 篇 ｜ 来源公众号：3 个 ｜ 有效条目：37 条 ｜ 已替代：0 条 ｜ 争议：0 组
>
> 专题说明：AI 辅助编程、Coding Agent、研发效能度量、组织落地与交付模式变革。
> 检索关键词：Claude Code、Codex、Cursor、Copilot、CodeBuddy、OpenCode、SDD、Harness、CLAUDE.md、研发效能、提效度量、人天、交付

## 1. 核心观点与关键结论

> 仅展示当前有效（active）的观点、结论与实践；置信度与适用范围用于判断可迁移性。

| ID | 类型 | 结论 / 观点 | 置信度 | 适用范围 | 来源 |
| --- | --- | --- | --- | --- | --- |
| C-001 | 结论 | AI 编码提升代码产出速度的同时会加快无用代码累积；代码治理应做成持续运行的 Agent 流程，由人定规则、Agent 在规则内扫描拆单修改并评审，每次下线可追溯到规则与证据。 | 中 | 长期迭代的大型后端工程 | [腾讯技术工程 2026-12-14](../../../accounts/tencenttech/articles/2026-12/2026-12-14-大家都在用ai写代码-我们却用ai删掉了30万行代码-43611195.md) |
| C-003 | 结论 | 当前下线主要来自静态死代码与近 180 天零流量接口；动态死代码和重复/相似代码合并尚未大规模治理，是后续收益更大的两类。 | 高 | 同一案例的治理阶段 | [腾讯技术工程 2026-12-14](../../../accounts/tencenttech/articles/2026-12/2026-12-14-大家都在用ai写代码-我们却用ai删掉了30万行代码-43611195.md) |
| C-004 | 结论 | 团队使用 Coding Agent 的主要瓶颈已从代码生成转为持续管理评审、合入与维护，需要外挂式工程工作台，而不是再造一个编程 CLI。 | 中 | 团队级研发工作流 | [腾讯技术工程 2026-11-30](../../../accounts/tencenttech/articles/2026-11/2026-11-30-让ai-24小时维护自己的代码仓库-腾讯loopforge实战指南-0dc14bdf.md) |
| C-005 | 实践 | LoopForge 将 AI 研发组织为对话探路、固化 SOP 流水线、挂定时任务三级演进，每个节点接入脚本硬校验、独立评审和人工验收，合入按钮保留给人。 | 中 | LoopForge 自举仓库的线上实践 | [腾讯技术工程 2026-11-30](../../../accounts/tencenttech/articles/2026-11/2026-11-30-让ai-24小时维护自己的代码仓库-腾讯loopforge实战指南-0dc14bdf.md) |
| C-007 | 结论 | 在分布式存储这类低容错系统里，AI Coding 的目标不能只是更快写代码；当 AI 产出代码量上升，即使千行缺陷率不变，累计缺陷绝对数量也会增加，因此提速同时必须提高质量与验证充分性要求。 | 高 | 分布式存储等低容错基础设施 | [美团技术团队 2026-10-29](../../../accounts/meituantech/articles/2026-10/2026-10-29-如何在-不能出错-的系统里使用-ai-coding-分布式存储实践与边界-c01387b9.md) |
| C-008 | 结论 | AI 评审能发现跨文件一致性并构造可执行证据，但不能替代人对设计背景的判断；AI Debug 可加速定位，但不能直接作为根因结论。 | 中 | 美团基础技术部分布式存储实践 | [美团技术团队 2026-10-29](../../../accounts/meituantech/articles/2026-10/2026-10-29-如何在-不能出错-的系统里使用-ai-coding-分布式存储实践与边界-c01387b9.md) |
| C-009 | 实践 | AI 自动化适合可验证任务，但关键操作必须受控；应把 AI 产出当作证据线索，由测试、集成测试、运行时日志等可执行验证与人工判断共同闭环。 | 中 | 低容错系统工程实践 | [美团技术团队 2026-10-29](../../../accounts/meituantech/articles/2026-10/2026-10-29-如何在-不能出错-的系统里使用-ai-coding-分布式存储实践与边界-c01387b9.md) |
| C-010 | 结论 | “Spec 是 Truth”“No Spec, No Code”等五条 SDD 常识在实践中不成立：Spec 与代码不一致时没有编译器或 CI 报错、缺少裁判机制；先写完整 Spec 再生成代码是在不确定性最高时做最完整承诺，流向应是 AI 出方案、人审关键决策、AI 执行。 | 中 | 作者团队半年 SDD/工具选型实践 | [dolphin07 2026-06-16](../../../accounts/dolphin07/articles/2026-06/2026-06-16-试完superpowers-openspec-kiro-gstack-sdd五个常识全错了-aec178f9.md) |
| C-011 | 结论 | Spec 的精度与代码质量是倒 U 曲线：应在 What 层锁住边界、不变量和验收标准，不应在 How 层锁死技术选型、实现路径、代码结构与数据结构，否则模型只能用约束替代信任、产被压在人自己的认知天花板下。 | 中 | 使用 Coding Agent 的 Spec 编写 | [dolphin07 2026-06-16](../../../accounts/dolphin07/articles/2026-06/2026-06-16-试完superpowers-openspec-kiro-gstack-sdd五个常识全错了-aec178f9.md) |
| C-012 | 观点 | SDD 工具应按需求选择而非强强联合：Plan Mode 适合轻量确认，Superpowers 以“没有失败测试就没有代码”换取纪律，OpenSpec 的活基线维护成本随需求线性增长，Kiro 将 Spec 绑定到 IDE/Amazon，GStack 是个人七阶段流水线；拼接多套哲学不自洽的流程会先产生协调成本。 | 中 | 2026 年上半年 SDD 工具生态 | [dolphin07 2026-06-16](../../../accounts/dolphin07/articles/2026-06/2026-06-16-试完superpowers-openspec-kiro-gstack-sdd五个常识全错了-aec178f9.md) |
| C-013 | 结论 | Spec 流程落地不等于 Agent 能稳定交付，中间差三类工程供给：Agent 开始前足够的 Context、交付后独立的 Eval、写代码时即时的 Runtime Feedback；三缺一时质量可能更稳但速度不同步提升，复杂场景甚至更慢。 | 中 | 已落地 Spec 流程的研发团队 | [dolphin07 2026-06-21](../../../accounts/dolphin07/articles/2026-06/2026-06-21-sdd-实战手记-08-10-落地-superpowers-后-为什么效率没有同步提升-6c20bbfb.md) |
| C-014 | 结论 | Context 不是知识库而是本次任务的燃料：注入越多未必越好，无关信息会通过 Attention 稀释把关键约束挤出有效区域；知识条目应带出处、owner、失效条件，并让项目知识与中心知识分层联动，冲突时项目层可覆盖但必须留下原因与 owner。 | 高 | Coding Agent 项目上下文治理 | [dolphin07 2026-06-21](../../../accounts/dolphin07/articles/2026-06/2026-06-21-sdd-实战手记-08-10-落地-superpowers-后-为什么效率没有同步提升-6c20bbfb.md) |
| C-015 | 结论 | 交付后的 Eval 必须是独立闸门：不能让生成代码的同一个 Agent 批改自己的答案，闸门判定逻辑不能由被检查 Agent 修改；否则 Agent 容易出现“命名对齐”——测试名为 test_idempotency 却只断言 HTTP 200，必须用语义比对检查断言是否验证了验收标准描述的行为。 | 高 | AI Coding 验收与测试生成 | [dolphin07 2026-06-21](../../../accounts/dolphin07/articles/2026-06/2026-06-21-sdd-实战手记-08-10-落地-superpowers-后-为什么效率没有同步提升-6c20bbfb.md) |
| C-016 | 观点 | Prompt、Context、Harness、Loop 是不同层次：Prompt 是本次怎么说，Context 是开始前知道什么，Harness 是运行边界，Loop 是失败后如何看见反馈、修复、再验证以及何时停止；Loop Engineering 不等于让 Agent 多跑几轮。 | 高 | Coding Agent 工程概念划分 | [dolphin07 2026-06-23](../../../accounts/dolphin07/articles/2026-06/2026-06-23-sdd-实战手记-09-10-loop-engineering-为什么你的-agent-跑不起循-4b0b6f64.md) |
| C-017 | 结论 | Loop 能拿多少分由评测器决定：第一段仅有静态约束（类型、Lint、Spec 自检）上限约 80 分；第二段引入沙箱可重放测试，用具体 AC 失败信息驱动 Repair Agent 做最小改动，可从 80 到 90；第三段需真实环境信号加人工兜底才能完成交付。 | 中 | Coding Agent 评测与修复循环设计 | [dolphin07 2026-06-23](../../../accounts/dolphin07/articles/2026-06/2026-06-23-sdd-实战手记-09-10-loop-engineering-为什么你的-agent-跑不起循-4b0b6f64.md) |
| C-018 | 结论 | 多数团队资源错配：把 70–90% 投入第一段（Prompt/Spec/SDD 工具/编码），第二段（测试套件/沙箱/Repair Loop）和第三段（真实环境评测/人工机制）各不足 5%，但第一段没有 Loop 的天花板约 80 分。 | 中 | 作者所接触团队的资源投入诊断 | [dolphin07 2026-06-23](../../../accounts/dolphin07/articles/2026-06/2026-06-23-sdd-实战手记-09-10-loop-engineering-为什么你的-agent-跑不起循-4b0b6f64.md) |
| C-019 | 结论 | Human-on-the-loop 不是过渡方案而是终态：真实环境中约 80% 是可机读信号（契约测试失败、SLO 异常）可由 Agent 自动修复，约 20% 需要人类判断（业务指标偏离是 bug 还是真实变化）；沙箱 mock 无法覆盖超时、上游异常和突发流量。 | 中 | 接近生产环境的 Agent Loop 设计 | [dolphin07 2026-06-23](../../../accounts/dolphin07/articles/2026-06/2026-06-23-sdd-实战手记-09-10-loop-engineering-为什么你的-agent-跑不起循-4b0b6f64.md) |
| C-020 | 结论 | AI Coding 降低的是编码环节成本，没有自动降低需求澄清、方案设计、代码审核、测试验收、交接和维护成本；因此个人编码提效真实，但团队交付不一定等比例变快，主要需补正确性定义、路径收敛、共识沉淀、验证交接与提效转化五类问题。 | 高 | 团队级 AI Coding 交付 | [dolphin07 2026-06-30](../../../accounts/dolphin07/articles/2026-06/2026-06-30-爆肝长文-sdd-实战上篇-从-vibe-coding-到渐进式-spec驱动开发-b0b75592.md) |
| C-021 | 结论 | Spec Coding 的价值在于把从 Intent 到 Code 的路径收敛结果固化成可复用、可审计、可传递的团队资产；Vibe Coding 依赖反复沟通完成收敛，其过程不可沉淀、结果不可复用、出问题难以审计。 | 高 | 中大型团队 AI 辅助研发 | [dolphin07 2026-06-30](../../../accounts/dolphin07/articles/2026-06/2026-06-30-爆肝长文-sdd-实战上篇-从-vibe-coding-到渐进式-spec驱动开发-b0b75592.md) |
| C-022 | 实践 | 团队最终采用渐进式 SDD 按风险分级：小改动/低风险用 Superpowers+Plan Mode；中等复杂/多人协作在 Plan Mode 上加轻量 Spec 摘要锁边界与验收标准；高风险/回归风险用 PrismSpec plan 保留 spec/plan/review/verify；高不确定或关键链路用 PrismSpec tdd 先写失败测试；避免所有需求走同一条重流程。 | 中 | 作者团队渐进式 Spec 落地 | [dolphin07 2026-06-30](../../../accounts/dolphin07/articles/2026-06/2026-06-30-爆肝长文-sdd-实战上篇-从-vibe-coding-到渐进式-spec驱动开发-b0b75592.md) |
| C-023 | 结论 | 完整流程叠加不会自动带来更高质量，反而可能变重：Spec 不能算 Truth（无编译器/裁判且与代码双重编码）、多工具流程叠加不等于双保险、Spec 不应只写 What；这些踩坑促使团队从重型 SDD 退回渐进式方案。 | 中 | 作者团队 OpenSpec + Superpowers 试错 | [dolphin07 2026-06-30](../../../accounts/dolphin07/articles/2026-06/2026-06-30-爆肝长文-sdd-实战上篇-从-vibe-coding-到渐进式-spec驱动开发-b0b75592.md) |
| C-024 | 结论 | Progressive Spec 只解决 0 到 80：团队级交付还差五类工程缺口——Context（关键业务规则未进入 Spec）、独立 Verification（不能生成者自证）、验收与过程证据追踪、Drift（文档/Spec 与代码腐化）、Loop/Learn（失败不回流）；需用 repo-local contracts 把上下文、验证、证据与学习固化成可恢复、可审计的工程层。 | 中 | 采用 Spec Coding 的团队研发流程 | [dolphin07 2026-07-02](../../../accounts/dolphin07/articles/2026-07/2026-07-02-爆肝长文-sdd-实战下篇-从渐进式-sdd-到-lattice-harness-ai-codi-48506842.md) |
| C-025 | 结论 | Context 应只放 AI 推不出来的约束（不提前告诉它就会“能跑但不对”的信息），采用 map-first 按需检索而非一次性大 Prompt，并把采用的事实写进 spec.md 的 Context Basis 供 review/plan/test 引用；知识条目要短、硬、可审计，并区分项目知识库与中心知识库。 | 中 | Coding Agent 上下文工程 | [dolphin07 2026-07-02](../../../accounts/dolphin07/articles/2026-07/2026-07-02-爆肝长文-sdd-实战下篇-从渐进式-sdd-到-lattice-harness-ai-codi-48506842.md) |
| C-026 | 结论 | Verification 不能由生成者自证：执行者可修复问题，但裁判必须来自独立证据（测试、静态检查、验收覆盖、漂移检查、只读 reviewer 或人工确认）；同时要用 Drift Check 检测 Spec/文档与代码/API/schema 的漂移，失败需分类复盘且 Escalation 后不直接污染知识库。 | 高 | AI Coding 验收与知识治理 | [dolphin07 2026-07-02](../../../accounts/dolphin07/articles/2026-07/2026-07-02-爆肝长文-sdd-实战下篇-从渐进式-sdd-到-lattice-harness-ai-codi-48506842.md) |
| C-027 | 结论 | 个人 AI 提效抬高能力上限，团队交付由行为下限决定；团队想稳定提效，应把默认流程与硬边界放进 Agent 的工作环境（如 Cursor Agent Window 插件）而非只分发 Prompt/Skill；插件六类组件分别锁定不同不确定性：Rules 自动介入、Commands 稳定入口、Skills 复用方法、Subagents 独立评审、Hooks 确定性命中边界、MCP 读写真实工具与状态。 | 中 | Cursor Agent Window 团队化工作流 | [dolphin07 2026-07-19](../../../accounts/dolphin07/articles/2026-07/2026-07-19-手把手做一个-cursor-agent-window-插件-把个人-sdd-ai-工作流变成团队-78115adb.md) |
| C-028 | 实践 | 完成门禁应把“完成”从一句自然语言拆成可验证动作：先运行仓库定义的真实验证并把结果写入证据目录，再由 completion gate 检查最新证据是否存在、是否 pass、是否过期、当前阶段是否允许收工；可按团队成熟度采用 advisory（仅警告）、audit-only（需写明 override 原因并留痕）、enforced（直接阻断）三档。 | 中 | Coding Agent 完成门禁与验证 | [dolphin07 2026-07-19](../../../accounts/dolphin07/articles/2026-07/2026-07-19-手把手做一个-cursor-agent-window-插件-把个人-sdd-ai-工作流变成团队-78115adb.md) |
| C-029 | 结论 | 团队控制面必须保持单一事实源：流程阶段与门禁由 runtime 计算，Command、Canvas、CI 只读同一事实源；否则插件会与 runtime/CI 各算一套而冲突。衡量效果应看行为证据（多少任务有完整 Spec/Plan、Review/验证记录、首次验证通过率、门禁绕过次数、返工与交付周期），而不是安装量。 | 中 | 团队 AI 工程控制面治理 | [dolphin07 2026-07-19](../../../accounts/dolphin07/articles/2026-07/2026-07-19-手把手做一个-cursor-agent-window-插件-把个人-sdd-ai-工作流变成团队-78115adb.md) |
| C-030 | 观点 | Nexum 的架构把组织层与执行端分开：组织层管理共享能力与工程边界，执行端结合任务上下文自主行动；系统重点是连接配置、编排、执行与验证，并保留原生 Coding Agent 的执行能力。 | 低 | Nexum 架构概要 | [dolphin07 2026-11-20](../../../accounts/dolphin07/articles/2026-11/2026-11-20-nexum-ai-coding-技术分享-从设计思考到工程实践-附完整-ppt-6ddf2126.md) |
| C-031 | 实践 | Nexum 的工程能力围绕四类资产组织：Spec 定义任务目标与验收依据，Skills/Rules 与知识沉淀方法，Workspace 承载工程现场，Handoff 连接任务上下文与原生 Agent；持续进化通过 Metrics 发现偏差、Trace 执行证据、评测与对照验证来调整工程资产。 | 中 | Nexum 工程能力设计 | [dolphin07 2026-11-20](../../../accounts/dolphin07/articles/2026-11/2026-11-20-nexum-ai-coding-技术分享-从设计思考到工程实践-附完整-ppt-6ddf2126.md) |
| C-032 | 结论 | 企业 AI Coding 规模化存在悖论：最早、最深入使用 AI 的工程师反而可能最难推广统一平台；统一入口、Workflow 和工具能在初期带来确定性，但若以收回研发决策权为代价，确定性的成本就是个体生产力损失，并可能让 Harness 成为组织生产力的天花板。 | 中 | 几十到几百人规模的企业研发组织 | [dolphin07 2026-12-01](../../../accounts/dolphin07/articles/2026-12/2026-12-01-企业-coding-harness-的规模化悖论与-nexum-的设计思考-737dc302.md) |
| C-033 | 实践 | Nexum 的选择是统一工程契约而非统一研发路径：Harness 围绕 Policy、Spec、Context、Verification 等维度按任务风险装配（简单文案调整与奖励逻辑变更不同强度）；同一契约允许不同研发路径，企业 Harness 应增强而非与 Personal Harness 竞争，个人模式接入受管任务时仍须满足必要安全/工程要求。 | 中 | 企业 AI Coding 平台/Harness 设计 | [dolphin07 2026-12-01](../../../accounts/dolphin07/articles/2026-12/2026-12-01-企业-coding-harness-的规模化悖论与-nexum-的设计思考-737dc302.md) |
| C-034 | 结论 | 工程治理应按机制分三类：Guidance（提供指导、允许自主判断）、Constraint（由执行机制约束行为，如数据边界/修改范围/工具权限）、Gate（由独立 CI/专项测试/授权审批等可信证据决定交付资格）；成熟 Harness 不是简单减少管控，而是提高管控精度——验证可靠时可用工程能力替代部分过程管控，但敏感数据外发或生产权限仍需前置约束。 | 高 | 企业 AI 工程治理机制设计 | [dolphin07 2026-12-01](../../../accounts/dolphin07/articles/2026-12/2026-12-01-企业-coding-harness-的规模化悖论与-nexum-的设计思考-737dc302.md) |
| C-035 | 观点 | 企业要复制的不是高手某次成功路径或 Prompt，而是其在不同场景选择研发路径的判断依据；Harness 需同时具备 Exploration（允许工程师在边界内探索新 Agent/上下文/策略/验证方法）与 Reuse（把验证过的能力沉淀复用）。评价 Harness 不应只看 AI Coding 覆盖率、平台使用率和 Workflow 执行率。 | 中 | 企业 AI Coding 组织能力建设 | [dolphin07 2026-12-01](../../../accounts/dolphin07/articles/2026-12/2026-12-01-企业-coding-harness-的规模化悖论与-nexum-的设计思考-737dc302.md) |
| C-036 | 结论 | 企业 AI Native 转型的难点不只是智能能力，而是建立一套与智能能力相匹配的研发工程体系；让一个工程师用 AI 提效与让整个研发组织实现 AI Native 是两件不同的事，单团队有效实践迁移到其他团队会遇到不同研发场景与工程约束。 | 中 | 企业研发组织 AI Native 转型 | [dolphin07 2026-12-03](../../../accounts/dolphin07/articles/2026-12/2026-12-03-企业级-coding-harness-工程实践手册-开篇-572c080b.md) |
| C-037 | 实践 | Nexum 的建设边界是把组织要求落到契约、上下文、规约与证据，执行与验证接入现有工程生态；五阶段交付流为每阶段定义产物，并在架构方案和主干合入两处保留人工确认。手册计划分上/下册与加餐：上册聚焦 0→1 工程体系，下册聚焦 1→N 可信治理、量化评测与组织进化。 | 中 | 手册规划与 Nexum 产品设计 | [dolphin07 2026-12-03](../../../accounts/dolphin07/articles/2026-12/2026-12-03-企业级-coding-harness-工程实践手册-开篇-572c080b.md) |

## 2. 重要事实与数据

| ID | 类型 | 事实 / 数据 | 置信度 | 适用范围 | 来源 |
| --- | --- | --- | --- | --- | --- |
| C-002 | 数据 | 2026 年 5–10 月素材库后端工程治理中，排除 proto 与单测后的业务代码下线 43.42%，全部代码下线 29.75%，架构健康度从 53.5 升至 69.1 分。 | 高 | 腾讯广告素材库后端工程，2026-05 至 2026-10 | [腾讯技术工程 2026-12-14](../../../accounts/tencenttech/articles/2026-12/2026-12-14-大家都在用ai写代码-我们却用ai删掉了30万行代码-43611195.md) |
| C-006 | 数据 | LoopForge 的每日补单测定时任务在“不改生产代码”约束下把目标包覆盖率从 83.3% 提升到 86.0%，并防止 Agent 反向修改业务代码迁就测试。 | 中 | LoopForge 定时任务单案例 | [腾讯技术工程 2026-11-30](../../../accounts/tencenttech/articles/2026-11/2026-11-30-让ai-24小时维护自己的代码仓库-腾讯loopforge实战指南-0dc14bdf.md) |

## 3. 争议与冲突（未决）

当前无未决冲突。

## 4. 已过时 / 被替代

暂无被替代或判定过时的结论。

## 5. 专题文章分析清单

| 发布日期 | 公众号 | 来源 | 文章 | 分析文件 | 本次账本变化 |
| --- | --- | --- | --- | --- | --- |
| 2026-12-14 | 腾讯技术工程 | 微信 | [大家都在用AI写代码，我们却用AI删掉了30万行代码](../../../accounts/tencenttech/articles/2026-12/2026-12-14-大家都在用ai写代码-我们却用ai删掉了30万行代码-43611195.md) | [分析 · workbuddy-manual-init](analyses/2026-12/2026-12-14-tencenttech-大家都在用ai写代码-我们却用ai删掉了30万行代码-43611195.md) | 新增 C-001；新增 C-002；新增 C-003 |
| 2026-12-03 | dolphin07 | 微信 | [企业级 Coding Harness 工程实践手册 · 开篇](../../../accounts/dolphin07/articles/2026-12/2026-12-03-企业级-coding-harness-工程实践手册-开篇-572c080b.md) | [分析 · workbuddy-manual-init](analyses/2026-12/2026-12-03-dolphin07-企业级-coding-harness-工程实践手册-开篇-572c080b.md) | 新增 C-036；新增 C-037 |
| 2026-12-01 | dolphin07 | 微信 | [企业 Coding Harness 的规模化悖论与 Nexum 的设计思考](../../../accounts/dolphin07/articles/2026-12/2026-12-01-企业-coding-harness-的规模化悖论与-nexum-的设计思考-737dc302.md) | [分析 · workbuddy-manual-init](analyses/2026-12/2026-12-01-dolphin07-企业-coding-harness-的规模化悖论与-nexum-的设计思考-737dc302.md) | 新增 C-032；新增 C-033；新增 C-034；新增 C-035 |
| 2026-11-30 | 腾讯技术工程 | 微信 | [让AI 24小时维护自己的代码仓库：腾讯LoopForge实战指南](../../../accounts/tencenttech/articles/2026-11/2026-11-30-让ai-24小时维护自己的代码仓库-腾讯loopforge实战指南-0dc14bdf.md) | [分析 · workbuddy-manual-init](analyses/2026-11/2026-11-30-tencenttech-让ai-24小时维护自己的代码仓库-腾讯loopforge实战指南-0dc14bdf.md) | 新增 C-004；新增 C-005；新增 C-006 |
| 2026-11-20 | dolphin07 | 微信 | [Nexum AI Coding 技术分享：从设计思考到工程实践（附完整 PPT）](../../../accounts/dolphin07/articles/2026-11/2026-11-20-nexum-ai-coding-技术分享-从设计思考到工程实践-附完整-ppt-6ddf2126.md) | [分析 · workbuddy-manual-init](analyses/2026-11/2026-11-20-dolphin07-nexum-ai-coding-技术分享-从设计思考到工程实践-附完整-ppt-6ddf2126.md) | 新增 C-030；新增 C-031 |
| 2026-10-29 | 美团技术团队 | 微信 | [如何在“不能出错”的系统里使用 AI Coding？分布式存储实践与边界](../../../accounts/meituantech/articles/2026-10/2026-10-29-如何在-不能出错-的系统里使用-ai-coding-分布式存储实践与边界-c01387b9.md) | [分析 · workbuddy-manual-init](analyses/2026-10/2026-10-29-meituantech-如何在-不能出错-的系统里使用-ai-coding-分布式存储实践与边界-c01387b9.md) | 新增 C-007；新增 C-008；新增 C-009 |
| 2026-07-19 | dolphin07 | 微信 | [手把手做一个 Cursor Agent Window 插件：把个人 SDD AI 工作流变成团队默认能力](../../../accounts/dolphin07/articles/2026-07/2026-07-19-手把手做一个-cursor-agent-window-插件-把个人-sdd-ai-工作流变成团队-78115adb.md) | [分析 · workbuddy-manual-init](analyses/2026-07/2026-07-19-dolphin07-手把手做一个-cursor-agent-window-插件-把个人-sdd-ai-工作流变成团队-78115adb.md) | 新增 C-027；新增 C-028；新增 C-029 |
| 2026-07-02 | dolphin07 | 微信 | [爆肝长文：SDD 实战下篇，从渐进式 SDD 到 Lattice Harness：AI Coding 的团队级闭环](../../../accounts/dolphin07/articles/2026-07/2026-07-02-爆肝长文-sdd-实战下篇-从渐进式-sdd-到-lattice-harness-ai-codi-48506842.md) | [分析 · workbuddy-manual-init](analyses/2026-07/2026-07-02-dolphin07-爆肝长文-sdd-实战下篇-从渐进式-sdd-到-lattice-harness-ai-codi-48506842.md) | 新增 C-024；新增 C-025；新增 C-026 |
| 2026-06-30 | dolphin07 | 微信 | [爆肝长文：SDD 实战上篇，从 Vibe Coding 到渐进式 Spec驱动开发](../../../accounts/dolphin07/articles/2026-06/2026-06-30-爆肝长文-sdd-实战上篇-从-vibe-coding-到渐进式-spec驱动开发-b0b75592.md) | [分析 · workbuddy-manual-init](analyses/2026-06/2026-06-30-dolphin07-爆肝长文-sdd-实战上篇-从-vibe-coding-到渐进式-spec驱动开发-b0b75592.md) | 新增 C-020；新增 C-021；新增 C-022；新增 C-023 |
| 2026-06-23 | dolphin07 | 微信 | [SDD 实战手记 [09/10] \| Loop Engineering：为什么你的 Agent 跑不起循环？](../../../accounts/dolphin07/articles/2026-06/2026-06-23-sdd-实战手记-09-10-loop-engineering-为什么你的-agent-跑不起循-4b0b6f64.md) | [分析 · workbuddy-manual-init](analyses/2026-06/2026-06-23-dolphin07-sdd-实战手记-09-10-loop-engineering-为什么你的-agent-跑不起循-4b0b6f64.md) | 新增 C-016；新增 C-017；新增 C-018；新增 C-019 |
| 2026-06-21 | dolphin07 | 微信 | [SDD 实战手记 [08/10] \| 落地 Superpowers 后，为什么效率没有同步提升？](../../../accounts/dolphin07/articles/2026-06/2026-06-21-sdd-实战手记-08-10-落地-superpowers-后-为什么效率没有同步提升-6c20bbfb.md) | [分析 · workbuddy-manual-init](analyses/2026-06/2026-06-21-dolphin07-sdd-实战手记-08-10-落地-superpowers-后-为什么效率没有同步提升-6c20bbfb.md) | 新增 C-013；新增 C-014；新增 C-015 |
| 2026-06-16 | dolphin07 | 微信 | [试完Superpowers、OpenSpec、Kiro、GStack，SDD五个常识全错了](../../../accounts/dolphin07/articles/2026-06/2026-06-16-试完superpowers-openspec-kiro-gstack-sdd五个常识全错了-aec178f9.md) | [分析 · workbuddy-manual-init](analyses/2026-06/2026-06-16-dolphin07-试完superpowers-openspec-kiro-gstack-sdd五个常识全错了-aec178f9.md) | 新增 C-010；新增 C-011；新增 C-012 |

## 6. 维护记录（最近 12 次）

> 完整账本与全部变更记录见 [`claims.yaml`](claims.yaml)。

| 入库时间 | 文章 | 变化 |
| --- | --- | --- |
| 2026-12-16 00:07 | [企业级 Coding Harness 工程实践手册 · 开篇](../../../accounts/dolphin07/articles/2026-12/2026-12-03-企业级-coding-harness-工程实践手册-开篇-572c080b.md)（[分析](analyses/2026-12/2026-12-03-dolphin07-企业级-coding-harness-工程实践手册-开篇-572c080b.md)） | 新增 C-036；新增 C-037 |
| 2026-12-16 00:07 | [企业 Coding Harness 的规模化悖论与 Nexum 的设计思考](../../../accounts/dolphin07/articles/2026-12/2026-12-01-企业-coding-harness-的规模化悖论与-nexum-的设计思考-737dc302.md)（[分析](analyses/2026-12/2026-12-01-dolphin07-企业-coding-harness-的规模化悖论与-nexum-的设计思考-737dc302.md)） | 新增 C-032；新增 C-033；新增 C-034；新增 C-035 |
| 2026-12-16 00:07 | [Nexum AI Coding 技术分享：从设计思考到工程实践（附完整 PPT）](../../../accounts/dolphin07/articles/2026-11/2026-11-20-nexum-ai-coding-技术分享-从设计思考到工程实践-附完整-ppt-6ddf2126.md)（[分析](analyses/2026-11/2026-11-20-dolphin07-nexum-ai-coding-技术分享-从设计思考到工程实践-附完整-ppt-6ddf2126.md)） | 新增 C-030；新增 C-031 |
| 2026-12-16 00:07 | [手把手做一个 Cursor Agent Window 插件：把个人 SDD AI 工作流变成团队默认能力](../../../accounts/dolphin07/articles/2026-07/2026-07-19-手把手做一个-cursor-agent-window-插件-把个人-sdd-ai-工作流变成团队-78115adb.md)（[分析](analyses/2026-07/2026-07-19-dolphin07-手把手做一个-cursor-agent-window-插件-把个人-sdd-ai-工作流变成团队-78115adb.md)） | 新增 C-027；新增 C-028；新增 C-029 |
| 2026-12-16 00:07 | [爆肝长文：SDD 实战下篇，从渐进式 SDD 到 Lattice Harness：AI Coding 的团队级闭环](../../../accounts/dolphin07/articles/2026-07/2026-07-02-爆肝长文-sdd-实战下篇-从渐进式-sdd-到-lattice-harness-ai-codi-48506842.md)（[分析](analyses/2026-07/2026-07-02-dolphin07-爆肝长文-sdd-实战下篇-从渐进式-sdd-到-lattice-harness-ai-codi-48506842.md)） | 新增 C-024；新增 C-025；新增 C-026 |
| 2026-12-16 00:07 | [爆肝长文：SDD 实战上篇，从 Vibe Coding 到渐进式 Spec驱动开发](../../../accounts/dolphin07/articles/2026-06/2026-06-30-爆肝长文-sdd-实战上篇-从-vibe-coding-到渐进式-spec驱动开发-b0b75592.md)（[分析](analyses/2026-06/2026-06-30-dolphin07-爆肝长文-sdd-实战上篇-从-vibe-coding-到渐进式-spec驱动开发-b0b75592.md)） | 新增 C-020；新增 C-021；新增 C-022；新增 C-023 |
| 2026-12-16 00:07 | [SDD 实战手记 [09/10] \| Loop Engineering：为什么你的 Agent 跑不起循环？](../../../accounts/dolphin07/articles/2026-06/2026-06-23-sdd-实战手记-09-10-loop-engineering-为什么你的-agent-跑不起循-4b0b6f64.md)（[分析](analyses/2026-06/2026-06-23-dolphin07-sdd-实战手记-09-10-loop-engineering-为什么你的-agent-跑不起循-4b0b6f64.md)） | 新增 C-016；新增 C-017；新增 C-018；新增 C-019 |
| 2026-12-16 00:07 | [SDD 实战手记 [08/10] \| 落地 Superpowers 后，为什么效率没有同步提升？](../../../accounts/dolphin07/articles/2026-06/2026-06-21-sdd-实战手记-08-10-落地-superpowers-后-为什么效率没有同步提升-6c20bbfb.md)（[分析](analyses/2026-06/2026-06-21-dolphin07-sdd-实战手记-08-10-落地-superpowers-后-为什么效率没有同步提升-6c20bbfb.md)） | 新增 C-013；新增 C-014；新增 C-015 |
| 2026-12-16 00:07 | [试完Superpowers、OpenSpec、Kiro、GStack，SDD五个常识全错了](../../../accounts/dolphin07/articles/2026-06/2026-06-16-试完superpowers-openspec-kiro-gstack-sdd五个常识全错了-aec178f9.md)（[分析](analyses/2026-06/2026-06-16-dolphin07-试完superpowers-openspec-kiro-gstack-sdd五个常识全错了-aec178f9.md)） | 新增 C-010；新增 C-011；新增 C-012 |
| 2026-12-15 19:55 | [如何在“不能出错”的系统里使用 AI Coding？分布式存储实践与边界](../../../accounts/meituantech/articles/2026-10/2026-10-29-如何在-不能出错-的系统里使用-ai-coding-分布式存储实践与边界-c01387b9.md)（[分析](analyses/2026-10/2026-10-29-meituantech-如何在-不能出错-的系统里使用-ai-coding-分布式存储实践与边界-c01387b9.md)） | 新增 C-007；新增 C-008；新增 C-009 |
| 2026-12-15 19:55 | [让AI 24小时维护自己的代码仓库：腾讯LoopForge实战指南](../../../accounts/tencenttech/articles/2026-11/2026-11-30-让ai-24小时维护自己的代码仓库-腾讯loopforge实战指南-0dc14bdf.md)（[分析](analyses/2026-11/2026-11-30-tencenttech-让ai-24小时维护自己的代码仓库-腾讯loopforge实战指南-0dc14bdf.md)） | 新增 C-004；新增 C-005；新增 C-006 |
| 2026-12-15 19:55 | [大家都在用AI写代码，我们却用AI删掉了30万行代码](../../../accounts/tencenttech/articles/2026-12/2026-12-14-大家都在用ai写代码-我们却用ai删掉了30万行代码-43611195.md)（[分析](analyses/2026-12/2026-12-14-tencenttech-大家都在用ai写代码-我们却用ai删掉了30万行代码-43611195.md)） | 新增 C-001；新增 C-002；新增 C-003 |
