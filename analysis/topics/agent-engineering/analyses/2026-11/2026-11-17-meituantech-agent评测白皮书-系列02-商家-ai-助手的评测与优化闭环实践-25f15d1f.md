---
schema_version: 1
article_uid: meituantech:2026-11-17:25f15d1f
account: meituantech
article_title: 《Agent评测白皮书》系列02：商家 AI 助手的评测与优化闭环实践
published_at: '2026-11-17T10:00:00+08:00'
source_url: https://tech.meituan.com/2026/11/17/Agent-Evaluation-White-Paper-02.html
source_kind: official
article_path: accounts/meituantech/articles/2026-11/2026-11-17-agent评测白皮书-系列02-商家-ai-助手的评测与优化闭环实践-25f15d1f.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-15T20:40:00+08:00'
ingested_at: '2026-12-15T20:31:02+08:00'
analyzer: workbuddy-manual-init
summary: 商家广告 Agent 的上线评判必须覆盖任务全过程（意图、工具/数据、规则和最终状态）；美团以真实巡检任务建 Benchmark，用评测器校准、错误分析和持续回归驱动 Agent 迭代。
key_points:
- 业务 Agent 评测不能只看最终回答是否像对，要验证意图、时间范围、工具调用、规则遵守和最终账户状态。
- 公开 Benchmark 与广告业务规则不同，不能直接当上线依据，需自建 Task 集/环境/判定机制。
- 评测体系要工程化：评测器校准、错误分析、持续回归与模型选型，形成可测、可信、可优化闭环。
claims:
- key: c1
  kind: conclusion
  statement: 评价商家广告助手能否用于生产，不能只看最终回答是否“像对的”，必须验证任务全过程是否正确完成，包括意图与时间范围理解、数据和工具调用、关键规则遵守、最终账户状态或交付物是否符合预期。
  evidence: 正文 1.1 明确列出上述生产判断维度，并说明 Agent 会读取持续变化的真实账户数据、调用多个工具并根据结果调整投放计划。
  confidence: high
  scope: 生产环境业务 Agent 评测
  relation: new
  targets: []
  note: ''
- key: c2
  kind: practice
  statement: 公开 Agent Benchmark 的任务、业务规则和数据与广告投放不同，不能直接作为上线依据；应复用其任务设计/环境构造/判定方法，围绕自身业务建立 Task 集、执行环境、判定机制和验证框架。
  evidence: 1.2 节对比业界 Benchmark 的共同思路后明确写出该结论，并提出以商家 AI 助手巡检任务建设业务 Benchmark。
  confidence: high
  scope: 企业业务 Agent 评测体系
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: 评测必须工程化为可测、可信、可优化的闭环：通过评测器校准、错误根因分析、可信评测流程和从单次评测到持续回归，同时推动 Agent 能力迭代与模型选型。
  evidence: 摘要、1.3 节目标及目录（评测器校准、根因分析、可信评测流程、持续回归）给出闭环构成；文章以图灵评测支撑持续回归与模型选型。
  confidence: medium
  scope: 商家广告助手评测项目
  relation: new
  targets: []
  note: 具体提升数值需查正文完整数据。
claim_effects:
- key: c1
  relation: new
  claim_id: C-021
  targets: []
- key: c2
  relation: new
  claim_id: C-022
  targets: []
- key: c3
  relation: new
  claim_id: C-023
  targets: []
open_questions:
- Benchmark 的规模、评测器一致性、线上与离线相关性数据在摘要中未披露。
---

## 文章速览

- **研究问题 / 背景**：商家广告助手是面向投放巡检、异常诊断、数据报告和计划编辑的业务 Agent，需要读取真实账户、调用多个工具、遵守投放规则，必要时改计划。
- **方法与材料**：美团《Agent 评测白皮书》系列第二篇，以商家 AI 助手的巡检任务为案例，介绍业务 Benchmark 设计与评测工程化。

## 核心观点与论证

文章先区分“回答像对”与“任务正确完成”。业务 Agent 的正确性必须拆到过程与结果：意图和时间范围是否理解准确、数据与工具调用是否正确、关键业务规则是否遵守、最终账户状态或交付物是否达标。公开 Benchmark 可以作为方法参考，但其任务覆盖、规则与数据不等同于广告业务，因此要建设自己的 Task 集、执行环境、判定机制和验证框架。之后通过评测器校准、错误归因分析、巡检任务优化、可信评测流程与持续回归形成闭环，并支撑模型选型。

## 关键结论、数据与事实

- 核心对象：商家广告助手的巡检任务；评测场景覆盖投放巡检、异常诊断、数据报告、计划编辑。
- 评测维度：意图/时间范围、数据与工具调用、规则遵守、最终状态/交付物。
- 工程化：评测器校准、根因分析、单次评测→持续回归、图灵评测支撑模型选型。
- 摘要未给出 Benchmark 任务数量、通过率提升或线上收益，需看正文表格。

## 对团队 / 业务的启示

业务 Agent 的评测用例应从真实任务和最终状态构造，而非只收集问答对；应同时维护“过程可追踪 + 结果可验证”的判断器，并做评测器校准，防止 Judge 本身漂移。把错误分析结果直接转成下一轮 Agent 修复或模型选择依据，避免评测只作上线前一次性报告。

## 局限、争议与待验证

本文偏方法与项目实践报告，摘要未披露样本量、标注一致性、评测器与人工一致率以及离线分数与线上效果的相关性；不同业务的规则复杂度差异会限制可迁移性。

## 关联阅读

与 [Agent 工程化与上下文工程](../README.md) 的评测、记忆与可观测性结论相关；可与阿里 RCA Agent 评测集实践、Keeta RSI 闭环互参。
