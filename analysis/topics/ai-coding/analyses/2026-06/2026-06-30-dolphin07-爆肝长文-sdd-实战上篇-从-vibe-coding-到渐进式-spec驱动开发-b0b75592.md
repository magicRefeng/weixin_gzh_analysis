---
schema_version: 1
article_uid: dolphin07:2026-06-30:b0b75592
account: dolphin07
article_title: 爆肝长文：SDD 实战上篇，从 Vibe Coding 到渐进式 Spec驱动开发
published_at: '2026-06-30T19:39:10+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484248&sn=4fdde2f1d9a2acd764eda7b0eb98f748
article_path: accounts/dolphin07/articles/2026-06/2026-06-30-爆肝长文-sdd-实战上篇-从-vibe-coding-到渐进式-spec驱动开发-b0b75592.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-16T00:20:00+08:00'
ingested_at: '2026-12-16T00:07:52+08:00'
analyzer: workbuddy-manual-init
summary: AI 降低编码成本却推高验收、交接和维护成本；Spec Coding 把路径收敛固化为团队资产，落地应按风险采用渐进式 SDD 而非重型流程。
key_points:
- AI Coding 个人编码提速真实，但团队未等比例加速；瓶颈转到正确性定义、路径收敛、共识沉淀、验证交接与提效转化。
- Vibe Coding 用廉价生成+昂贵反复沟通完成路径收敛，结果不可沉淀/复用/审计；Spec Coding 把收敛结果变成可交接工件。
- 团队踩坑后收敛为渐进式 SDD：小改动用 Plan Mode、中等用轻量 Spec 摘要、高风险留存 spec/plan/review/verify、关键链路走 TDD；完整流程叠加反而变重。
claims:
- key: c1
  kind: conclusion
  statement: AI Coding 降低的是编码环节成本，没有自动降低需求澄清、方案设计、代码审核、测试验收、交接和维护成本；因此个人编码提效真实，但团队交付不一定等比例变快，主要需补正确性定义、路径收敛、共识沉淀、验证交接与提效转化五类问题。
  evidence: 文章引言与问题定义指出：编码只是交付链路一环，前面需求/方案和后面 review/测试/发布不同步压缩会导致验收更贵、返工；并明确“个人提效真实、团队提效困难”。
  confidence: high
  scope: 团队级 AI Coding 交付
  relation: new
  targets: []
  note: 作者经验判断，无量化对照。
- key: c2
  kind: conclusion
  statement: Spec Coding 的价值在于把从 Intent 到 Code 的路径收敛结果固化成可复用、可审计、可传递的团队资产；Vibe Coding 依赖反复沟通完成收敛，其过程不可沉淀、结果不可复用、出问题难以审计。
  evidence: 文章用决策点相乘导致的路径爆炸说明 Intent→Code 路径呈指数级，团队需要共识路径；并对比 Vibe Coding（Prompt 多轮迭代）与 Spec Coding（把幂等、余额不为负、失败不重试等约束提前结构化）。
  confidence: high
  scope: 中大型团队 AI 辅助研发
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: 团队最终采用渐进式 SDD 按风险分级：小改动/低风险用 Superpowers+Plan Mode；中等复杂/多人协作在 Plan Mode 上加轻量 Spec 摘要锁边界与验收标准；高风险/回归风险用 PrismSpec plan 保留 spec/plan/review/verify；高不确定或关键链路用 PrismSpec tdd 先写失败测试；避免所有需求走同一条重流程。
  evidence: 文章“上篇结论”给出按需求类型的方案表，并将方法收敛为自研 PrismSpec skills，覆盖需求澄清、Spec、Plan/TDD 分流、实现、验证与收束。
  confidence: medium
  scope: 作者团队渐进式 Spec 落地
  relation: new
  targets: []
  note: 为作者团队方案，效果数据未披露。
- key: c4
  kind: conclusion
  statement: 完整流程叠加不会自动带来更高质量，反而可能变重：Spec 不能算 Truth（无编译器/裁判且与代码双重编码）、多工具流程叠加不等于双保险、Spec 不应只写 What；这些踩坑促使团队从重型 SDD 退回渐进式方案。
  evidence: 文章第六节列出三个坑：迷信 Spec is Truth 造成双重编码损耗，代码才是真相；迷信流程控制导致叠加工具后流程变重；把 Spec 理解得太窄只描述 What。
  confidence: medium
  scope: 作者团队 OpenSpec + Superpowers 试错
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-020
  targets: []
- key: c2
  relation: new
  claim_id: C-021
  targets: []
- key: c3
  relation: new
  claim_id: C-022
  targets: []
- key: c4
  relation: new
  claim_id: C-023
  targets: []
open_questions:
- 渐进式分级标准如何量化（风险等级、改动范围、回归面）？PrismSpec 的提效与返工数据尚未给出。
---

## 文章速览

- **研究问题 / 背景**：AI 写代码已很快，为什么团队研发体系没有等比例变快？如何从 Vibe Coding 走向可落地的 Spec Coding？
- **方法与材料**：作者从真实业务团队的 Spec Coding 实践出发，复盘 OpenSpec、Superpowers、Plan Mode、Kiro、GStack 等工具试用与踩坑。

## 核心观点与论证

文章先拆解交付链路：编码成本下降，但需求澄清、方案设计、review、测试、发布、维护没有被同步压缩，结果可能出现“编码快了但验收更贵”“前后环节吃掉节省”“个人提效无法变成团队提效”。作者认为 AI 替人选择路径的 Vibe 模式虽然降低了代码成本，却把成本转移到多轮沟通，且收敛过程不可沉淀。Spec Coding 则是把多轮对话收敛出的边界、不变量、验收标准提前结构化，变成可交接的资产。但团队实践发现重型流程会出现双重编码、流程叠加变重等问题，因此转向按需求风险选择强度的渐进式 SDD。

## 关键结论、数据与事实

- 五类问题：正确性定义、路径收敛、共识沉淀、验证交接、提效转化。
- 渐进式分级：小改动 Superpowers+Plan Mode；中等复杂 Plan Mode+轻量 Spec 摘要；高风险 PrismSpec plan（spec/plan/review/verify）；高不确定/关键链路 PrismSpec tdd。
- 三个踩坑：Spec 不是 Truth；流程叠加≠双保险；Spec 不只是 What。

## 对团队 / 业务的启示

团队落地不必在“完全 Vibe”与“重型 SDD”间二选一：先按改动风险、协作人数、回归影响分档，低风险任务用轻控制点，高风险任务再要求完整工件和验证。Spec 应聚焦边界、不变量与验收标准，避免把实现细节写死。文档与代码重叠时以代码和测试为事实依据，减少双重维护。

## 局限、争议与待验证

文章来自作者团队实践，未提供提效、返工率、缺陷率等量化数据；分级标准主要靠经验，未给出可操作阈值。PrismSpec 为作者自研方案，存在方法推广立场；重型流程在强合规场景是否必要仍需更多案例。

## 关联阅读

属于 [AI Coding 工程化与度量](../README.md)；与《SDD 实战下篇》《Loop Engineering》《五个常识全错》为同系列，可与 LoopForge、AIDE 的验证门禁对照。
