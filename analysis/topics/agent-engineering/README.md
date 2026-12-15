<!-- AUTO-GENERATED: 由 scripts/repo.py rebuild 生成，请勿手工编辑；更新方式见 docs/workflow.md。 -->
# Agent 工程化与上下文工程 · 专题学习汇总

> 最后更新：2026-12-15 19:55 ｜ 分析文章：7 篇 ｜ 来源公众号：3 个 ｜ 有效条目：20 条 ｜ 已替代：0 条 ｜ 争议：0 组
>
> 专题说明：Agent 架构、上下文工程、工具调用、记忆、评测、安全与生产化。
> 检索关键词：Agent、智能体、Harness、Context Engineering、上下文工程、MCP、工具调用、多智能体、Agent 评测、长期记忆

## 1. 核心观点与关键结论

> 仅展示当前有效（active）的观点、结论与实践；置信度与适用范围用于判断可迁移性。

| ID | 类型 | 结论 / 观点 | 置信度 | 适用范围 | 来源 |
| --- | --- | --- | --- | --- | --- |
| C-001 | 结论 | Agent 场景下，文件存储需要同时提供标准 POSIX 语义、跨沙箱/会话状态持久化和多 Agent 共享访问，而不能只交付裸文件系统实例。 | 高 | Agent 构建与运行时平台 | [字节跳动技术团队 2026-12-10](../../../accounts/bytedancetech/articles/2026-12/2026-12-10-efs-agentic-workspace-面向-ai-agent-的高性能文件工作区-a461e492.md) |
| C-002 | 观点 | EFS Workspace 将文件存储的供给单位从文件系统实例上移到业务目录空间 Filespace，以模板化交付支撑数十万至数十亿级工作空间。 | 中 | 火山引擎 EFS 的场景设计与产品方案 | [字节跳动技术团队 2026-12-10](../../../accounts/bytedancetech/articles/2026-12/2026-12-10-efs-agentic-workspace-面向-ai-agent-的高性能文件工作区-a461e492.md) |
| C-003 | 实践 | 双链路访问（沙箱走 FSX 客户端、用户与应用走 S3 API）使数据不依赖沙箱在线即可读写，为缩短冷启动和跨环境交付提供基础。 | 中 | EFS Agentic Workspace 产品能力 | [字节跳动技术团队 2026-12-10](../../../accounts/bytedancetech/articles/2026-12/2026-12-10-efs-agentic-workspace-面向-ai-agent-的高性能文件工作区-a461e492.md) |
| C-005 | 结论 | 跨 Agent 上下文落地的首要工程约束是规模：项目文档与历史会话积累到数百份后，全量拼入窗口会推高 Token 消耗、稀释关键信息并降低推理准确率，必须转为分层按需读取。 | 高 | 多 Agent 协作中的项目知识、历史会话与经验记录 | [字节跳动技术团队 2026-12-08](../../../accounts/bytedancetech/articles/2026-12/2026-12-08-从-interoperable-context-看-ai-agent-演进-跨工具上下文底座该如-8e2cd12c.md) |
| C-006 | 结论 | 只靠开放协议不足以支撑企业协作：Agent Plugins 1.0 目前未包含 hooks，自动记忆流转存在规范空白；团队场景还需要多租户隔离、个人记忆隔离和目录级权限管理。 | 中 | OpenViking 工程实践与当前 Agent 插件生态 | [字节跳动技术团队 2026-12-08](../../../accounts/bytedancetech/articles/2026-12/2026-12-08-从-interoperable-context-看-ai-agent-演进-跨工具上下文底座该如-8e2cd12c.md) |
| C-007 | 结论 | Skill 的质量检查与安全扫描只能验证元数据规范和静态风险，无法判断业务规则是否符合预期，必须再通过在线测试和批量评测验证。 | 高 | AgentKit 技能中心 | [字节跳动技术团队 2026-12-01](../../../accounts/bytedancetech/articles/2026-12/2026-12-01-agentkit-实战-从-能跑-到-可信-让-skill-经得起生产检验-dc661125.md) |
| C-008 | 实践 | AgentKit 将 Skill 交付流程做成创建、质量检查、安全扫描、在线测试、批量评测、版本修订与发布闭环；退款审核示例中评测给出 P0 调优建议，定位到 SKILL.md 第 17 行删除冲突的“退款期限统一使用 15 天”规则后重新发布。 | 中 | AgentKit 产品演示案例 | [字节跳动技术团队 2026-12-01](../../../accounts/bytedancetech/articles/2026-12/2026-12-01-agentkit-实战-从-能跑-到-可信-让-skill-经得起生产检验-dc661125.md) |
| C-009 | 观点 | 企业级 Skill 进入生产前应与代码一样做版本化验证与发布，而不是创建后直接交给业务 Agent 使用。 | 高 | 企业级 Skill 资产管理 | [字节跳动技术团队 2026-12-01](../../../accounts/bytedancetech/articles/2026-12/2026-12-01-agentkit-实战-从-能跑-到-可信-让-skill-经得起生产检验-dc661125.md) |
| C-010 | 结论 | Coding Agent 熟悉项目需要同时解决“如何表达项目语义”和“如何用执行反馈改进后续任务”两个问题：本体负责共同语义模型，RSI 负责以执行反馈改进研发流程，Memory 负责知识保存与复用。 | 高 | AI Coding / 项目级 Agent | [腾讯技术工程 2026-11-13](../../../accounts/tencenttech/articles/2026-11/2026-11-13-不只是memory-ontology如何让coding-agent越用越懂项目-702fc31b.md) |
| C-011 | 结论 | 业务概念不能靠文本相似度替代：同一句“订单完成”在不同系统可能对应支付、出库或签收，必须用对象、关系、条件和适用范围显式建模；同时本体表达规则不等于确认实际数据满足规则，后者仍需查询数据与检查。 | 高 | 企业业务知识建模与项目知识治理 | [腾讯技术工程 2026-11-13](../../../accounts/tencenttech/articles/2026-11/2026-11-13-不只是memory-ontology如何让coding-agent越用越懂项目-702fc31b.md) |
| C-012 | 观点 | 作者团队在内部研发 Loop 中尝试按三层组织项目知识，并结合本体、Memory 与 RSI，使后续任务能复用已确认知识并减少重复错误，但具体量化收益尚待验证。 | 中 | 作者所属团队的内部研发实践 | [腾讯技术工程 2026-11-13](../../../accounts/tencenttech/articles/2026-11/2026-11-13-不只是memory-ontology如何让coding-agent越用越懂项目-702fc31b.md) |
| C-013 | 结论 | 企业绝大多数团队不训练基础模型，模型权重固定时 RSI 只能落在模型外围的工程系统：本轮沉淀的形式化规则、验证脚本、评测工具与实验台账改变下一轮的问题发现、实验和裁定方式。 | 中 | 使用固定基础模型的算法/工程团队 | [阿里技术 2026-12-10](../../../accounts/alitech/articles/2026-12/2026-12-10-可规模化的-verifier-是-rsi-的核心-通过实战讲述如何使用形式化验证与-critic-58a3a402.md) |
| C-014 | 结论 | 可规模化 Critic/Verifier 是 RSI 的核心瓶颈：当方案生成与实验执行可大规模并行时，系统识别问题与验证改进的能力必须同步扩展，否则新增算力难以转化为有效改进。 | 中 | Agent Swarm 自迭代研发系统 | [阿里技术 2026-12-10](../../../accounts/alitech/articles/2026-12/2026-12-10-可规模化的-verifier-是-rsi-的核心-通过实战讲述如何使用形式化验证与-critic-58a3a402.md) |
| C-016 | 结论 | 证明 RCA Agent 改动有效，必须在真实故障构成的评测集上比较研判结果；工具接入成功、单测通过或 Coding Agent 宣布完成都不能直接证明业务判断变好。 | 高 | RCA / 故障研判 Agent | [阿里技术 2026-12-03](../../../accounts/alitech/articles/2026-12/2026-12-03-如何为-rca-agent-构建高质量评测集-来自真实故障的实践与取舍-0b57ae29.md) |
| C-017 | 实践 | RCA 评测集可借鉴 Coding 的“固定环境—可重复验证—失败再修改”闭环，使不同模型、提示词、工具和 Agent 版本在相同条件下可比；它也可成为 Agent 从给建议走向执行操作的放权依据。 | 中 | 企业运维 RCA Agent 评测 | [阿里技术 2026-12-03](../../../accounts/alitech/articles/2026-12/2026-12-03-如何为-rca-agent-构建高质量评测集-来自真实故障的实践与取舍-0b57ae29.md) |
| C-018 | 结论 | “Agent in Sandbox”把 Harness、会话状态和沙箱放在同一容器，会把任务生命周期绑死在执行环境上；等待模型、工具或人工审批时容器不能回收，故障时任务也难恢复，规模增长后难以为继。 | 高 | 长任务、云端托管 Agent 平台 | [阿里技术 2026-12-01](../../../accounts/alitech/articles/2026-12/2026-12-01-serverless-harness-日-2000-万任务的-qoder-云端托管智能体架构跃迁-642ba78e.md) |
| C-020 | 结论 | Serverless Harness 需要让任务独立于客户端连接存在并支持进程/机器故障后的状态恢复与环境重建；同时敏感凭据应留在沙箱之外，通过受控代理完成鉴权与调用，以降低提示词注入泄露风险。 | 高 | 多租户云端 Agent 运行时 | [阿里技术 2026-12-01](../../../accounts/alitech/articles/2026-12/2026-12-01-serverless-harness-日-2000-万任务的-qoder-云端托管智能体架构跃迁-642ba78e.md) |

## 2. 重要事实与数据

| ID | 类型 | 事实 / 数据 | 置信度 | 适用范围 | 来源 |
| --- | --- | --- | --- | --- | --- |
| C-004 | 事实 | 2026 年 12 月 7 日 OpenAI、微软、英伟达和 Notion 联合发布 Interoperable Context 公开信，主张用户与团队上下文应依托 MCP、AGENTS.md、Agent Skills、Agent Plugins 等开放标准跨 Agent 复用。 | 高 | 行业公开信主张 | [字节跳动技术团队 2026-12-08](../../../accounts/bytedancetech/articles/2026-12/2026-12-08-从-interoperable-context-看-ai-agent-演进-跨工具上下文底座该如-8e2cd12c.md) |
| C-015 | 数据 | 随着自我改进规则持续补充，作者实践中的外围规则与校验代码增长到近万行，构成显著的工程资产与维护复杂度。 | 中 | 作者过去三个月的工程实践 | [阿里技术 2026-12-10](../../../accounts/alitech/articles/2026-12/2026-12-10-可规模化的-verifier-是-rsi-的核心-通过实战讲述如何使用形式化验证与-critic-58a3a402.md) |
| C-019 | 数据 | Qoder Cloud Agents 日任务量三个月内从十万级增至 2000 多万；重构后会话启动耗时 P99 低于 500 毫秒、单用户支持 1 万并发、沙箱综合成本约为常驻模式的 1%，相同底座模型下端到端有效任务评分比同类平台高 15.7 分。 | 中 | 阿里 Qoder Cloud Agents，2026 年生产数据 | [阿里技术 2026-12-01](../../../accounts/alitech/articles/2026-12/2026-12-01-serverless-harness-日-2000-万任务的-qoder-云端托管智能体架构跃迁-642ba78e.md) |

## 3. 争议与冲突（未决）

当前无未决冲突。

## 4. 已过时 / 被替代

暂无被替代或判定过时的结论。

## 5. 专题文章分析清单

| 发布日期 | 公众号 | 文章 | 分析文件 | 本次账本变化 |
| --- | --- | --- | --- | --- |
| 2026-12-10 | 字节跳动技术团队 | [EFS Agentic Workspace，面向 AI Agent 的高性能文件工作区](../../../accounts/bytedancetech/articles/2026-12/2026-12-10-efs-agentic-workspace-面向-ai-agent-的高性能文件工作区-a461e492.md) | [分析 · workbuddy-manual-init](analyses/2026-12/2026-12-10-bytedancetech-efs-agentic-workspace-面向-ai-agent-的高性能文件工作区-a461e492.md) | 新增 C-001；新增 C-002；新增 C-003 |
| 2026-12-10 | 阿里技术 | [可规模化的 Verifier 是 RSI 的核心：通过实战讲述如何使用形式化验证与 Critic Model 驾驭 Agent Swarm（纯干货）](../../../accounts/alitech/articles/2026-12/2026-12-10-可规模化的-verifier-是-rsi-的核心-通过实战讲述如何使用形式化验证与-critic-58a3a402.md) | [分析 · workbuddy-manual-init](analyses/2026-12/2026-12-10-alitech-可规模化的-verifier-是-rsi-的核心-通过实战讲述如何使用形式化验证与-critic-58a3a402.md) | 新增 C-013；新增 C-014；新增 C-015 |
| 2026-12-08 | 字节跳动技术团队 | [从 Interoperable Context 看 AI Agent 演进：跨工具上下文底座该如何落地？](../../../accounts/bytedancetech/articles/2026-12/2026-12-08-从-interoperable-context-看-ai-agent-演进-跨工具上下文底座该如-8e2cd12c.md) | [分析 · workbuddy-manual-init](analyses/2026-12/2026-12-08-bytedancetech-从-interoperable-context-看-ai-agent-演进-跨工具上下文底座该如-8e2cd12c.md) | 新增 C-004；新增 C-005；新增 C-006 |
| 2026-12-03 | 阿里技术 | [如何为 RCA Agent 构建高质量评测集？——来自真实故障的实践与取舍](../../../accounts/alitech/articles/2026-12/2026-12-03-如何为-rca-agent-构建高质量评测集-来自真实故障的实践与取舍-0b57ae29.md) | [分析 · workbuddy-manual-init](analyses/2026-12/2026-12-03-alitech-如何为-rca-agent-构建高质量评测集-来自真实故障的实践与取舍-0b57ae29.md) | 新增 C-016；新增 C-017 |
| 2026-12-01 | 阿里技术 | [Serverless Harness：日 2000 万任务的 Qoder 云端托管智能体架构跃迁](../../../accounts/alitech/articles/2026-12/2026-12-01-serverless-harness-日-2000-万任务的-qoder-云端托管智能体架构跃迁-642ba78e.md) | [分析 · workbuddy-manual-init](analyses/2026-12/2026-12-01-alitech-serverless-harness-日-2000-万任务的-qoder-云端托管智能体架构跃迁-642ba78e.md) | 新增 C-018；新增 C-019；新增 C-020 |
| 2026-12-01 | 字节跳动技术团队 | [AgentKit 实战：从 “能跑” 到 “可信”，让 Skill 经得起生产检验](../../../accounts/bytedancetech/articles/2026-12/2026-12-01-agentkit-实战-从-能跑-到-可信-让-skill-经得起生产检验-dc661125.md) | [分析 · workbuddy-manual-init](analyses/2026-12/2026-12-01-bytedancetech-agentkit-实战-从-能跑-到-可信-让-skill-经得起生产检验-dc661125.md) | 新增 C-007；新增 C-008；新增 C-009 |
| 2026-11-13 | 腾讯技术工程 | [不只是Memory：Ontology如何让Coding Agent越用越懂项目？](../../../accounts/tencenttech/articles/2026-11/2026-11-13-不只是memory-ontology如何让coding-agent越用越懂项目-702fc31b.md) | [分析 · workbuddy-manual-init](analyses/2026-11/2026-11-13-tencenttech-不只是memory-ontology如何让coding-agent越用越懂项目-702fc31b.md) | 新增 C-010；新增 C-011；新增 C-012 |

## 6. 维护记录（最近 12 次）

> 完整账本与全部变更记录见 [`claims.yaml`](claims.yaml)。

| 入库时间 | 文章 | 变化 |
| --- | --- | --- |
| 2026-12-15 19:55 | [Serverless Harness：日 2000 万任务的 Qoder 云端托管智能体架构跃迁](../../../accounts/alitech/articles/2026-12/2026-12-01-serverless-harness-日-2000-万任务的-qoder-云端托管智能体架构跃迁-642ba78e.md)（[分析](analyses/2026-12/2026-12-01-alitech-serverless-harness-日-2000-万任务的-qoder-云端托管智能体架构跃迁-642ba78e.md)） | 新增 C-018；新增 C-019；新增 C-020 |
| 2026-12-15 19:55 | [如何为 RCA Agent 构建高质量评测集？——来自真实故障的实践与取舍](../../../accounts/alitech/articles/2026-12/2026-12-03-如何为-rca-agent-构建高质量评测集-来自真实故障的实践与取舍-0b57ae29.md)（[分析](analyses/2026-12/2026-12-03-alitech-如何为-rca-agent-构建高质量评测集-来自真实故障的实践与取舍-0b57ae29.md)） | 新增 C-016；新增 C-017 |
| 2026-12-15 19:55 | [可规模化的 Verifier 是 RSI 的核心：通过实战讲述如何使用形式化验证与 Critic Model 驾驭 Agent Swarm（纯干货）](../../../accounts/alitech/articles/2026-12/2026-12-10-可规模化的-verifier-是-rsi-的核心-通过实战讲述如何使用形式化验证与-critic-58a3a402.md)（[分析](analyses/2026-12/2026-12-10-alitech-可规模化的-verifier-是-rsi-的核心-通过实战讲述如何使用形式化验证与-critic-58a3a402.md)） | 新增 C-013；新增 C-014；新增 C-015 |
| 2026-12-15 19:55 | [不只是Memory：Ontology如何让Coding Agent越用越懂项目？](../../../accounts/tencenttech/articles/2026-11/2026-11-13-不只是memory-ontology如何让coding-agent越用越懂项目-702fc31b.md)（[分析](analyses/2026-11/2026-11-13-tencenttech-不只是memory-ontology如何让coding-agent越用越懂项目-702fc31b.md)） | 新增 C-010；新增 C-011；新增 C-012 |
| 2026-12-15 19:55 | [AgentKit 实战：从 “能跑” 到 “可信”，让 Skill 经得起生产检验](../../../accounts/bytedancetech/articles/2026-12/2026-12-01-agentkit-实战-从-能跑-到-可信-让-skill-经得起生产检验-dc661125.md)（[分析](analyses/2026-12/2026-12-01-bytedancetech-agentkit-实战-从-能跑-到-可信-让-skill-经得起生产检验-dc661125.md)） | 新增 C-007；新增 C-008；新增 C-009 |
| 2026-12-15 19:55 | [从 Interoperable Context 看 AI Agent 演进：跨工具上下文底座该如何落地？](../../../accounts/bytedancetech/articles/2026-12/2026-12-08-从-interoperable-context-看-ai-agent-演进-跨工具上下文底座该如-8e2cd12c.md)（[分析](analyses/2026-12/2026-12-08-bytedancetech-从-interoperable-context-看-ai-agent-演进-跨工具上下文底座该如-8e2cd12c.md)） | 新增 C-004；新增 C-005；新增 C-006 |
| 2026-12-15 19:55 | [EFS Agentic Workspace，面向 AI Agent 的高性能文件工作区](../../../accounts/bytedancetech/articles/2026-12/2026-12-10-efs-agentic-workspace-面向-ai-agent-的高性能文件工作区-a461e492.md)（[分析](analyses/2026-12/2026-12-10-bytedancetech-efs-agentic-workspace-面向-ai-agent-的高性能文件工作区-a461e492.md)） | 新增 C-001；新增 C-002；新增 C-003 |
