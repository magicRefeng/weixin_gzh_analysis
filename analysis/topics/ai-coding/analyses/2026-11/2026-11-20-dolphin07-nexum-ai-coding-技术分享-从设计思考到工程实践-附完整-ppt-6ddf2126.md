---
schema_version: 1
article_uid: dolphin07:2026-11-20:6ddf2126
account: dolphin07
article_title: Nexum AI Coding 技术分享：从设计思考到工程实践（附完整 PPT）
published_at: '2026-11-20T22:42:12+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484521&sn=ad3cda3b2f80c2003f41eb7ab7ae5677
article_path: accounts/dolphin07/articles/2026-11/2026-11-20-nexum-ai-coding-技术分享-从设计思考到工程实践-附完整-ppt-6ddf2126.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-16T00:20:00+08:00'
ingested_at: '2026-12-16T00:07:57+08:00'
analyzer: workbuddy-manual-init
summary: Nexum 技术分享以“从个人生产力到组织生产力”为主线，概括组织层共享能力/边界与执行端自主行动的架构，以及 Spec/Skills、Workspace/Handoff、Metrics/Trace 等设计。
key_points:
- 分享分为 WHY/WHAT/工程能力/持续进化/HOW/总结，主线是把个人经验转化为可复用的工程能力。
- 组织层管理共享能力与工程边界，执行端结合任务上下文自主行动；架构连接配置、编排、执行与验证，并保留原生 Coding Agent 能力。
- 工程侧由 Spec 定义目标与验收、Skills/Rules/知识沉淀方法、Workspace 承载现场、Handoff 交接原生 Agent；通过指标、Trace、评测与对照持续改进工程资产。
claims:
- key: c1
  kind: viewpoint
  statement: Nexum 的架构把组织层与执行端分开：组织层管理共享能力与工程边界，执行端结合任务上下文自主行动；系统重点是连接配置、编排、执行与验证，并保留原生 Coding Agent 的执行能力。
  evidence: 文章 02 节“WHAT｜总体架构与 Agent 协同”给出该分层描述，并称架构重点是连接配置、编排、执行与验证，保留原生 Coding Agent 执行能力。
  confidence: low
  scope: Nexum 架构概要
  relation: new
  targets: []
  note: 仅来自 PPT 摘要文字，细节与边界需看幻灯片图片和源码。
- key: c2
  kind: practice
  statement: Nexum 的工程能力围绕四类资产组织：Spec 定义任务目标与验收依据，Skills/Rules 与知识沉淀方法，Workspace 承载工程现场，Handoff 连接任务上下文与原生 Agent；持续进化通过 Metrics 发现偏差、Trace 执行证据、评测与对照验证来调整工程资产。
  evidence: 文章 03、04 节分别列出 Spec & Skills、Workspace & Handoff，以及 Metrics、Trace 与 Context Engineering；04 节称“通过指标发现偏差，结合执行证据提出改进假设，再经过评测与对照验证调整工程资产”。
  confidence: medium
  scope: Nexum 工程能力设计
  relation: new
  targets: []
  note: 摘要级描述，具体机制未在正文展开。
claim_effects:
- key: c1
  relation: new
  claim_id: C-030
  targets: []
- key: c2
  relation: new
  claim_id: C-031
  targets: []
open_questions:
- 本文为 11 页 PPT 的文字摘要，关键图表与实现细节在图片中，架构有效性与收益数据未在正文给出。
---

## 文章速览

- **研究问题 / 背景**：团队内部 AI Coding 技术分享，试图系统梳理企业级 AI Coding 的设计思考、架构与落地实践。
- **方法与材料**：以 11 页 PPT 文字摘要呈现，主线为“从个人生产力到组织生产力”，结合真实研发任务说明 Nexum 的架构与交互设计。

## 核心观点与论证

文章按 WHY→WHAT→工程能力→持续进化→HOW→总结展开：AI Coding 带来研发范式变化，企业落地要解决组织协作、能力复用、交付治理与持续改进；Nexum 不以再做一个 Coding CLI 为目标，而是组织层管理共享能力与工程边界，执行端由原生 Agent 结合任务上下文自主行动。工程能力由 Spec & Skills、Workspace & Handoff 构成：Spec 明确目标与验收依据，Skills/Rules/知识沉淀方法，Workspace 保留任务现场，Handoff 把任务与上下文交给原生 Agent。持续改进则依赖 Metrics、Trace、评测和对照验证。最后用“演出自动下架”场景串联业务规则、代码与验证。

## 关键结论、数据与事实

- 六部分结构：WHY、WHAT、工程能力（Spec & Skills、Workspace & Handoff）、持续进化（Metrics/Trace/Context Engineering）、HOW、总结。
- 组织层 vs 执行端：共享能力与工程边界 vs 按任务上下文自主行动。
- 工程资产闭环：指标发现偏差→执行证据→评测/对照→调整工程资产。

## 对团队 / 业务的启示

可作为企业 AI Coding 平台的能力清单：先明确组织层提供哪些共享契约与知识、执行端保留哪些原生 Agent 自由度，再补齐 Spec/验收、Workspace 现场、Handoff 与可观测性。不要把平台做成固定 Workflow 的壳，需保留原生 Agent 能力并让指标与 Trace 支撑持续改进。

## 局限、争议与待验证

正文只是 PPT 摘要，关键架构图、演示案例与实现细节在图片中，无法据此验证具体机制和收益；没有量化数据或与替代方案的对照。Nexum 属作者团队自研，存在推广立场。文中“演出自动下架”仅为示例场景，不能证明通用性。

## 关联阅读

属于 [AI Coding 工程化与度量](../README.md)；与《企业 Coding Harness 的规模化悖论》《企业级 Coding Harness 工程实践手册·开篇》同系列，可与 Codex Harness、LoopForge 互参。
