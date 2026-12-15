---
schema_version: 1
article_uid: dolphin07:2026-07-26:139884e0
account: dolphin07
article_title: Claude Code 删掉 80% 系统提示词：AI Agent 的治理正在从文字迁移到系统
published_at: '2026-07-26T10:50:28+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484308&sn=31a17055857ff67a3ed05387b9203716
article_path: accounts/dolphin07/articles/2026-07/2026-07-26-claude-code-删掉-80-系统提示词-ai-agent-的治理正在从文字迁移到系统-139884e0.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-16T00:20:00+08:00'
ingested_at: '2026-12-16T00:07:56+08:00'
analyzer: workbuddy-manual-init
summary: Claude Code 删减 >80% 系统提示词而编码评测无显著损失，说明治理正从自然语言规则迁移到系统结构；但该结果不能外推到安全/资金等确定性场景。
key_points:
- 规则会产生“决策债务”：冲突或过时的规则消耗模型决策注意力，模型越强补偿型规则折旧越快。
- 上下文应分层：System Prompt 管身份与通用边界，CLAUDE.md 管仓库用途与推断不出的约束，Skills 按需加载，References 放当前任务材料，权限/审批/测试放 Harness。
- 删减只针对模型已覆盖且无工程价值的规则；安全、合规、资金、生产发布、数据删除仍需确定性控制；80% 结论来自 Claude Code 自家模型与评测。
claims:
- key: c1
  kind: fact
  statement: 2026 年 7 月 25 日，Claude Code 团队的 Thariq 分享：面向 Claude Opus 5、Claude Fable 5 等新模型，团队删除了超过 80% 的 Claude Code 系统提示词，编码评测没有出现可测量的损失。该结果为原文披露，作者提醒不能推导为所有 Agent 都应删掉 80% 提示词。
  evidence: 文章开头引用 Thariq 在 X 的分享及数字，文末“资料说明”标注基于其长文《The new rules of context engineering for Claude 5 models》，并明确指出 80% 来自 Claude Code 团队对新模型和自家编码评测的结果。
  confidence: medium
  scope: Claude Code 特定模型与内部编码评测
  relation: new
  targets: []
  note: 二手转述 + 厂商自报评测，无独立复现。
- key: c2
  kind: conclusion
  statement: 上下文中的规则不是免费的，会产生“决策债务”：系统提示词、CLAUDE.md、Skills、Memory 与用户输入可能互相冲突，模型需要判断优先级、适用范围和真实意图，消耗的不只是 Token 还有决策注意力；模型越强，用于补偿模型能力的旧规则折旧越快，可能从护栏变成噪声。
  evidence: 文章以系统提示词“适当位置留下文档”、Skill“不要添加注释”、用户“照旧版本行为实现”同时出现为例，并定义“决策债务”；还举 Claude Code 从“默认不写注释/不多行文档字符串”收敛为“写出与周围代码一致的代码”为例。
  confidence: high
  scope: Coding Agent 长期上下文与规则治理
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: AI Agent 治理正从自然语言文字约束迁移到系统结构：按“模型可自行判断 / 按需加载 / 必须由系统强制”分工，身份与通用边界放 System Prompt，仓库用途与不可推断约束放 CLAUDE.md/AGENTS.md，流程知识放 Skills 按需触发，当前任务材料放 References，权限/审批/测试放 Harness；能用接口状态机表达的边界不应写成长篇说明。
  evidence: 文章给出上下文分层表与任务列表工具例子：不用 9000 多字符描述使用场景，而是清晰定义 pending/in_progress/completed 三态并声明同一时间只能一个进行中，让模型从接口理解边界；以及“能否从代码推断”等五个减法检查问题。
  confidence: high
  scope: Agent 上下文工程与治理设计
  relation: new
  targets: []
  note: ''
- key: c4
  kind: conclusion
  statement: 提示词减法有严格边界：应删除的是已被模型能力覆盖且没有明确工程价值的规则；安全、合规、资金、生产发布、数据删除等一次错误代价高的任务不能用“让模型自行判断”替代确定性控制，少写规则不等于放弃规则。
  evidence: 文章末节“少写规则，不等于放弃规则”明确列出高代价场景需要确定性控制，并提醒 80% 结论不能普适化。
  confidence: high
  scope: 企业级 Agent 治理
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-036
  targets: []
- key: c2
  relation: new
  claim_id: C-037
  targets: []
- key: c3
  relation: new
  claim_id: C-038
  targets: []
- key: c4
  relation: new
  claim_id: C-039
  targets: []
open_questions:
- 如何系统性识别“补偿型规则”并验证删除后回归风险？不同模型的规则折旧速度如何评估？
---

## 文章速览

- **研究问题 / 背景**：Claude Code 团队删掉超 80% 系统提示词且编码评测无显著损失，这说明上下文工程在发生什么变化？
- **方法与材料**：作者转述 Thariq 2026-07-25 的 X 长文《The new rules of context engineering for Claude 5 models》，结合自身实践做解读。

## 核心观点与论证

作者认为 80% 不只是 Token 优化故事，而是治理重心的迁移。过去模型能力不足，团队用系统提示词、CLAUDE.md、Skills 不断补规则；但规则之间存在组合关系，模型要判断每条规则是否适用、彼此冲突时谁优先，这形成“决策债务”，消耗模型的决策注意力。当模型能根据代码风格和任务语义做出更好的局部判断时，补偿型规则就会折旧甚至变成噪声。文章据此主张把治理从易冲突的自然语言迁移到更稳定的系统结构：哪些交模型判断、哪些按需加载、哪些由权限/测试等系统强制。

## 关键结论、数据与事实

- 事实：2026-07-25，Thariq 分享 Claude Code 面向 Opus 5/Fable 5 等新模型删除 >80% 系统提示词，编码评测无可测量损失（原文披露）。
- 决策债务：规则占用 Token 与决策注意力；模型越强，补偿型规则折旧越快。
- 分层建议：System Prompt 身份/环境/通用边界；CLAUDE.md 仓库用途与坑；Skills 特定流程按需；References 当前任务材料；Harness 管权限/审批/测试。
- 边界：安全/合规/资金/发布/删数据等需确定性控制；80% 来自特定模型与评测。

## 对团队 / 业务的启示

清理 CLAUDE.md/AGENTS.md/Skills 时，可以按“能否从代码直接推断、是否只在特定任务需要、是否必须系统强制”逐条分类，删掉模型已会的通用工程师常识，把真实项目约束保留为短硬条目，把流程方法拆成按需 Skill，把权限与不可逆操作交给 Harness。不要拿“删 80%”当普适目标，也不要把“少写”误解为放松治理。

## 局限、争议与待验证

文章是对一手分享的解读，没有给出 Claude Code 内部评测细节、模型版本差异和删减前后对照数据；80% 的可迁移性存疑。上下文分层表是原则性框架，尚未说明各类边界冲突时的优先级判定机制；规则删减后的长期回归风险也需按任务评估。

## 关联阅读

属于 [Agent 工程化与上下文工程](../README.md)；与《Superpowers 效率复盘》的 Context/Eval、Codex Harness 的上下文/权限分层、腾讯 Ontology+Memory 的项目知识治理互参。
