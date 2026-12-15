---
schema_version: 1
article_uid: dolphin07:2026-07-02:48506842
account: dolphin07
article_title: 爆肝长文：SDD 实战下篇，从渐进式 SDD 到 Lattice Harness：AI Coding 的团队级闭环
published_at: '2026-07-02T19:45:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484260&sn=61c7102cae2a478aeea7463413a0f6d6
article_path: accounts/dolphin07/articles/2026-07/2026-07-02-爆肝长文-sdd-实战下篇-从渐进式-sdd-到-lattice-harness-ai-codi-48506842.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-16T00:20:00+08:00'
ingested_at: '2026-12-16T00:07:54+08:00'
analyzer: workbuddy-manual-init
summary: Spec 只能解决 0 到 80，团队级闭环需 Lattice Harness 补 Context、独立 Verification、验收追踪、Drift、Loop/Learn 五缺口，并以 repo-local contracts 固化状态与证据。
key_points:
- Spec 落地后仍有五类缺口：Context、独立 Verification、验收与过程证据追踪、Drift Check、Loop/Learn；裁判必须来自独立证据。
- Context 只放 AI 推不出来的约束，采用 map-first 按需检索，并把采用的事实写进 spec.md 的 Context Basis；知识条目短、硬、可审计。
- Lattice 把上下文、验证、证据和学习做成仓库内契约，使下一位 Agent、下一次会话或 CI 能从仓库恢复状态，而非依赖聊天记忆。
claims:
- key: c1
  kind: conclusion
  statement: Progressive Spec 只解决 0 到 80：团队级交付还差五类工程缺口——Context（关键业务规则未进入 Spec）、独立 Verification（不能生成者自证）、验收与过程证据追踪、Drift（文档/Spec 与代码腐化）、Loop/Learn（失败不回流）；需用 repo-local contracts 把上下文、验证、证据与学习固化成可恢复、可审计的工程层。
  evidence: 文章列出五缺口对照表并提出 Lattice 接在 PrismSpec 之后，将控制点落成仓库内契约（spec/plan/review/verify、lattice/context、guide.sh/status/task 脚本），下一位 Agent/CI 可从仓库恢复状态。
  confidence: medium
  scope: 采用 Spec Coding 的团队研发流程
  relation: new
  targets: []
  note: 作者自研 Lattice 方案，效果数据未披露。
- key: c2
  kind: conclusion
  statement: Context 应只放 AI 推不出来的约束（不提前告诉它就会“能跑但不对”的信息），采用 map-first 按需检索而非一次性大 Prompt，并把采用的事实写进 spec.md 的 Context Basis 供 review/plan/test 引用；知识条目要短、硬、可审计，并区分项目知识库与中心知识库。
  evidence: 文章 2.1–2.4 给出判断标准与目录结构（README 地图、external.md、knowledge/），要求知识条目包含来源与适用上下文，并提出项目知识与中心知识分工。
  confidence: medium
  scope: Coding Agent 上下文工程
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: Verification 不能由生成者自证：执行者可修复问题，但裁判必须来自独立证据（测试、静态检查、验收覆盖、漂移检查、只读 reviewer 或人工确认）；同时要用 Drift Check 检测 Spec/文档与代码/API/schema 的漂移，失败需分类复盘且 Escalation 后不直接污染知识库。
  evidence: 文章第三节把 Verification 拆成确定性卡口、验收覆盖（验收标准连到测试）、Drift Check；第四节要求失败分类（不然无法复盘）并在 Escalation 后隔离知识。
  confidence: high
  scope: AI Coding 验收与知识治理
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-024
  targets: []
- key: c2
  relation: new
  claim_id: C-025
  targets: []
- key: c3
  relation: new
  claim_id: C-026
  targets: []
open_questions:
- 五类缺口各自对交付质量/返工的量化贡献是多少？Drift Check 与独立 Verification 的误报和成本如何？
---

## 文章速览

- **研究问题 / 背景**：团队已用 Spec Coding 让 AI 少跑散，但“谁证明这次交付真做对了”、业务规则临场补、验收证据不稳定等问题仍在。
- **方法与材料**：作者在 PrismSpec 之上建设 Lattice Harness 的实践总结，提出五个缺口与仓库内工程契约设计。

## 核心观点与论证

文章把 Spec 的作用界定为“少跑散”，但它只覆盖 0–80 分；剩余部分无法靠更厚的 Spec 解决。作者列出五类缺口：上下文（关键规则没进 Spec，方向仍会错）、裁判（生成者自证不可靠）、追踪（验收标准/测试/代码/证据断链）、漂移（API/schema/错误码与 Spec 腐化）、学习（失败停在终端下次从零）。Lattice 的做法不是再加一层流程，而是把关键控制点做成 repo-local contracts：用文件状态和命令协议让下一个 Agent、会话或 CI 能恢复上下文并检查证据。Context 被定位为“帮助 Agent 少看错少漏看”，不是代码真相源；采用的事实必须进入 Spec 的 Context Basis。

## 关键结论、数据与事实

- 五缺口：Context、独立 Verification、验收追踪、Drift、Loop/Learn。
- Context 规则：只放 AI 推不出的约束；map-first 按需检索；事实写入 spec.md 的 Context Basis；知识条目含来源与适用上下文。
- Verification：确定性卡口、验收标准→测试映射、Drift Check、只读 reviewer/人工；失败分类并防止污染知识库。

## 对团队 / 业务的启示

团队在已有 Spec 流程上补“工程闭环”比继续加文档更有效：让仓库而不是聊天记录承载阶段状态与证据，把验收标准连到测试，把关键规则以短条目进入 Spec 的 Context Basis。独立裁判可以由脚本、只读评审 Agent 或人组成，但绝不能由写代码的同一 Agent 自判。

## 局限、争议与待验证

文章是作者自研 Lattice/PrismSpec 的方案说明，未给量化效果、引入成本或维护开销；五缺口优先级可能因团队而异。Drift Check、独立 reviewer 和知识保鲜都需要持续人工投入，规模化后的误报率和知识冲突治理尚未验证。

## 关联阅读

属于 [AI Coding 工程化与度量](../README.md)；与《SDD 实战上篇》《Superpowers 效率复盘》《Loop Engineering》同系列，可与 Codex Harness、LoopForge 的验证/恢复设计互参。
