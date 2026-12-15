---
schema_version: 1
article_uid: meituantech:2026-10-22:accd18e6
account: meituantech
article_title: 从 LOOP 到图探索 —— 算法模型的 AutoResearch 自进化系统架构演进之路
published_at: '2026-10-22T10:00:00+08:00'
source_url: https://tech.meituan.com/2026/10/22/LOOP-AutoResearch.html
source_kind: official
article_path: accounts/meituantech/articles/2026-10/2026-10-22-从-loop-到图探索-算法模型的-autoresearch-自进化系统架构演进之路-accd18e6.md
topic: search-recsys-algorithm
topic_title: 搜索推荐算法与大模型
analyzed_at: '2026-12-15T20:40:00+08:00'
ingested_at: '2026-12-15T20:30:59+08:00'
analyzer: workbuddy-manual-init
summary: 美团把 AutoResearch 从单线程 LOOP 演化为 CyclicGraph Engine，用异步状态机、业务知识闭环和证据校验支撑云端长期运行；两个项目任务耗时较人工基线降约 85% 和 83%。
key_points:
- 算法工程师大量时间耗在等待训练和重复迭代；AutoResearch 将研究循环交给 Agent。
- 架构经 V1 云端 LOOP→V2 异步+显式状态机→V3 CyclicGraph 图探索三次演进。
- 两个不同项目耗时下降约 85%/83%；一个方案已推全上线，另一个全部 12 个预估目标超过人工基线；增益来自架构本身是作者判断。
claims:
- key: c1
  kind: data
  statement: 在结构、目标和场景不同的两个业务建模项目中，美团 AutoResearch 系统单任务完成耗时较人工基线分别减少约 85% 和 83%；一个方案已自主推导并推全上线取得线上收益，另一个多目标项目在全部 12 个预估目标上超过人工基线。
  evidence: 引言直接给出两个项目数据，并称唯一共同点是同一套系统架构。
  confidence: medium
  scope: 美团两个算法建模项目
  relation: new
  targets: []
  note: 作者据双案例推断增益来自架构；样本量小，非随机对照。
- key: c2
  kind: conclusion
  statement: AutoResearch 在企业云端要从单线程 LOOP 走向 CyclicGraph Engine 与显式状态机：核心是把研究任务的异步迭代、状态持久化和多分支探索显式化，而非把 Karpathy 原型脚本简单搬进云。
  evidence: 摘要归纳三次架构重构：单线程 LOOP 探索→CyclicGraph Engine 图探索，用状态机保证长周期稳定；第 3 节列出 V1/V2/V3 演进。
  confidence: medium
  scope: 企业云端算法研究自动化
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: 无人值守自进化系统的可信度要靠机制而非模型自觉：原始指标与 diff 作为证据、上下文隔离与交叉验证、二级人机校验 Skill 草稿、归因分析与 Harness 约束；同时用业务知识库、真实大闭环和经验沉淀提供研究上下文。
  evidence: 摘要及第 4-5 节目录：业务知识库、渐进式调研、真实大闭环；可信度设计包括原始证据优先、上下文隔离交叉验证、二级人机校验、归因、Harness 决定系统上限。
  confidence: medium
  scope: AutoResearch 类自进化系统
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-007
  targets: []
- key: c2
  relation: new
  claim_id: C-008
  targets: []
- key: c3
  relation: new
  claim_id: C-009
  targets: []
open_questions:
- 两个项目样本量、人工基线差异和评测口径需补充；图探索在更多任务上的可复现性待验证。
---

## 文章速览

- **研究问题 / 背景**：算法工程师的日常被“改代码—提交训练—等待—看日志—决定下一步”切碎，一天往往只有 2~3 次实质迭代。
- **方法与材料**：从 Karpathy 开源的 AutoResearch 教学原型出发，经历三次架构重构，形成美团云端业务建模自进化系统，并给出两个项目效果。

## 核心观点与论证

原型以极简三文件（program.md、train.py、prepare.py）让 LLM 在夜间自动做实验。企业化后遇到长周期不稳定、上下文爆炸、实验分支管理与可信度等问题。系统从单线程 LOOP 搬到云端，再演进为异步循环 + 显式状态机，最终做成 CyclicGraph Engine 支持图式探索；并结合业务知识库、真实业务大闭环和执行经验沉淀，使系统能在新场景中自主调研和迭代，而不是只会改训练脚本。

## 关键结论、数据与事实

- 效果：两个不同业务建模项目单任务耗时比人工基线减少约 85% / 83%；一个项目方案已推全上线并有收益，另一个项目全部 12 个预估目标超过人工基线。
- 可信度：原始指标与 diff、上下文隔离与交叉验证、二级人机校验、归因、Harness 约束。
- 启示：自进化的收益不止是省时间，还包括把实验过程证据沉淀为可复用知识。

## 对团队 / 业务的启示

可将 AutoResearch 类能力先用于有明确可验证指标的离线优化任务（如参数、策略、数据配方搜索），并要求：①原始指标和变更可追溯；②多分支状态可恢复；③关键结论通过独立校验/人审；④业务知识库提前注入。不要直接用于无明确验收指标或不可回滚的线上变更。

## 局限、争议与待验证

效果来自两个项目案例，不是大规模对照试验；“增益来自架构本身”是作者推断。系统复杂度和维护成本、模型越强后手工设计的 Workflow/Skills 是否成为瓶颈仍需观察。文章未详列失败率、人工接管率与算力成本。

## 关联阅读

属于 [搜索推荐算法与大模型](../README.md)；可与美团 SLM 推理引擎、AIDE 的语义层/评测实践互参。
