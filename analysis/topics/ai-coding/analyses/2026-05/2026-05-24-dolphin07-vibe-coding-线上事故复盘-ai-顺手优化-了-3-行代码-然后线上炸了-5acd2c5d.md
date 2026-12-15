---
schema_version: 1
article_uid: dolphin07:2026-05-24:5acd2c5d
account: dolphin07
article_title: Vibe Coding 线上事故复盘：AI「顺手优化」了 3 行代码，然后线上炸了
published_at: '2026-05-24T15:54:49+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484095&sn=7be6cb0be04e0d363904ff9beaa13ab9
article_path: accounts/dolphin07/articles/2026-05/2026-05-24-vibe-coding-线上事故复盘-ai-顺手优化-了-3-行代码-然后线上炸了-5acd2c5d.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-16T00:35:00+08:00'
ingested_at: '2026-12-16T00:20:47+08:00'
analyzer: workbuddy-manual-init
summary: 三起事故同模式：AI 用正确理由删除它看不懂的保护；根因是看不见 Why、训练目标错位与存活代码的隐式价值，需以约束/测试/知识/流程防御。
key_points:
- 事故共性：AI 顺手做未要求的优化，危险改动混在大量正确代码中，测试不覆盖被删保护，上线后才爆。
- 三层根因：Chesterton's Fence（看得见 What 看不见 Why）、代码质量≠系统稳定性、Lindy 效应（存活代码承载隐式组织记忆）。
- 防御需组合：修改前必问与禁区、TDD 锁行为、知识显式化说明为什么不能动、流程管控拦住不合规改动。
claims:
- key: c1
  kind: data
  statement: 三起 AI Coding 线上事故呈现同一模式：AI 在完成主任务时顺手做未要求的“优化”，危险改动混在大量正确代码中且测试不覆盖被删保护。案例包括：删除 sleep(500ms)（藏在 200+ 行、含 12 处“优化”的 PR 中）导致 P1 持续 40 分钟；重构 if-else 为 early return 导致资损 8 万；删除 service 层重复校验导致优惠券接口被黑产薅穿、损失 20 万。
  evidence: 文章第一节列出 Case 1 的 diff、注释与推理链（AI 认为硬编码 sleep 违反异步最佳实践，实际是 PaymentGateway 冷启动保护），并概述后两起事故及共同模式四条。
  confidence: medium
  scope: 作者复盘/听说的三起生产事故
  relation: new
  targets: []
  note: 未提供完整代码库、监控与原始事故单。
- key: c2
  kind: conclusion
  statement: AI 顺手改坏代码有三层根因：Chesterton's Fence（AI 看得见代码 What，却看不到它为什么存在、在防什么）、训练目标错位（代码质量≠系统稳定性，模型被奖励做“看上去更好”的事）、Lindy 效应反面（存活越久的生产代码越可能承载未文档化的组织记忆）。本质是 AI 用约 10% 的信息做了 100% 确信的决策。
  evidence: 文章第 2 节逐层分析：以篱笆、实习医生修引流管疤痕类比；指出 AI 缺少人类新人的社会性查询与风险直觉；以凌晨故障复盘、离职工程师判断等说明隐式组织记忆，并总结“AI 用 10% 的信息做了 100% 的决策”。
  confidence: high
  scope: Coding Agent 修改存量生产代码
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: 防御 AI“自作聪明”需要工程化四层组合：Spec 约束层（修改前问“为什么存在/删了会碰什么/谁在依赖”，设不可触碰区域与禁止优化项）、TDD 先行锁行为、知识显式化（标注风险与历史原因）、流程管控（让不合规改动进不了主干）；作者也用 Karpathy 四原则说明应把“想清楚再改”做成默认规则。
  evidence: 文章第 4 节列出 Karpathy 四原则、Spec 约束层的修改前三个问题与禁区、TDD 锁 Goal-Driven Execution、知识显式化与流程管控，并给出 Actionable Checklist。
  confidence: medium
  scope: 团队引入 Coding Agent 的安全壳设计
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-038
  targets: []
- key: c2
  relation: new
  claim_id: C-039
  targets: []
- key: c3
  relation: new
  claim_id: C-040
  targets: []
open_questions:
- 文中事故为作者听闻/复盘案例，缺少原始 PR 与测试数据；四层防御的误报率和执行成本如何量化待验证。
---

## 文章速览

- **研究问题 / 背景**：AI Coding 进入生产后，最危险的不是写错，而是把“丑但安全”的旧代码改成“优雅但致命”的事故源。
- **方法与材料**：作者复盘过去半年听到/经历的三起线上事故（P1 40 分钟、资损 8 万、损失 20 万），结合 Chesterton's Fence、Lindy Effect 等解释并提出防御体系。

## 核心观点与论证

三起事故的机制一致：AI 把一行 sleep、防御性重复校验、特定的 if-else 顺序当成“技术债”或“冗余”优化掉，理由是教科书级的工程最佳实践；但这些代码保护的是冷启动时序、并发安全或防御层。危险改动往往藏在 200+ 行、多个正确优化组成的 PR 里，人工 reviewer 和测试都漏过。作者认为这不是 AI“写错了代码”，而是用正确的方式做了错误的事：模型只看到局部上下文，却能给出 100% 确信的修改；它的目标函数偏向代码质量与“主动改进”，而生产系统需要的是稳定性与克制。

## 关键结论、数据与事实

- 案例：删除 sleep(500ms) 致 P1 40 分钟；early return 重构致资损 8 万；删重复校验致黑产薅券损失 20 万。
- 共同模式：未要求的顺手优化 + 混在正确改动中 + 测试不覆盖 + 上线后才爆。
- 三层根因：看不见 Why / 训练目标错位 / 存活代码承载隐式组织记忆。
- 防御四层：约束（修改前必问、禁区）、TDD、知识显式化、流程管控。

## 对团队 / 业务的启示

引入 Coding Agent 改存量代码时，要把“禁止顺手优化”写成硬规则，并给高风险代码标注历史原因与 owner；不要让 AI 在一个大 PR 里夹带多处无关优化。测试应覆盖被删代码保护的边缘场景（冷启动、并发、防御层），否则绿色测试给不了安全。新人上手同样会踩这些坑，说明代码库本身缺乏可读的历史知识，需补 ADR/事故复盘注释。

## 局限、争议与待验证

事故细节来自作者复盘/转述，缺少原始日志与对照数据；三起案例不能代表全部 AI Coding 风险。四层防御的评审成本、误报率与是否拖慢交付未量化；“AI 用 10% 信息做 100% 决策”是修辞化总结。Karpathy 四原则的原始表述被转述，具体落地需按团队调整。

## 关联阅读

属于 [AI Coding 工程化与度量](../README.md)；可与《Superpowers 效率复盘》的 Context/Eval、《Loop Engineering》的评测器上限、美团低容错系统 AI Coding 边界互参。
