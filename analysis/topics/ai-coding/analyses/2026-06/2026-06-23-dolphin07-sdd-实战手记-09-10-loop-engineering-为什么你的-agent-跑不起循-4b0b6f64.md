---
schema_version: 1
article_uid: dolphin07:2026-06-23:4b0b6f64
account: dolphin07
article_title: SDD 实战手记 [09/10] | Loop Engineering：为什么你的 Agent 跑不起循环？
published_at: '2026-06-23T19:56:26+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484235&sn=56a11eff67ab722b7295e31945bd814b
article_path: accounts/dolphin07/articles/2026-06/2026-06-23-sdd-实战手记-09-10-loop-engineering-为什么你的-agent-跑不起循-4b0b6f64.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-16T00:20:00+08:00'
ingested_at: '2026-12-16T00:07:51+08:00'
analyzer: workbuddy-manual-init
summary: Loop Engineering 不是让 Agent 多跑几轮，而是设计逐级更强的评测器：静态约束约 80 分封顶，沙箱测试到 90，真实环境与人工兜底才到交付。
key_points:
- 区分 Prompt/Context/Harness/Loop：Loop 是失败后如何看见反馈、修复、再验证与何时停止。
- 评测器决定上限：静态约束约 80 分，沙箱可重放测试从 80 到 90，真实环境信号与人工判断完成交付；修复 Agent 应最小改动，反馈要具体到失败 AC 的期望/实际。
- 多数团队把 70–90% 资源投在第一段而第二、三段各不足 5%，但第一段无 Loop 天花板仍约 80；需把资源转向沙箱测试与真实环境评测。
claims:
- key: c1
  kind: viewpoint
  statement: Prompt、Context、Harness、Loop 是不同层次：Prompt 是本次怎么说，Context 是开始前知道什么，Harness 是运行边界，Loop 是失败后如何看见反馈、修复、再验证以及何时停止；Loop Engineering 不等于让 Agent 多跑几轮。
  evidence: 文章用嵌套框图区分四者，并指出团队误区：以为设一个 /loop 反复改代码跑测试就是 Loop，实际 5 轮后代码可能比第 1 轮更差。
  confidence: high
  scope: Coding Agent 工程概念划分
  relation: new
  targets: []
  note: ''
- key: c2
  kind: conclusion
  statement: Loop 能拿多少分由评测器决定：第一段仅有静态约束（类型、Lint、Spec 自检）上限约 80 分；第二段引入沙箱可重放测试，用具体 AC 失败信息驱动 Repair Agent 做最小改动，可从 80 到 90；第三段需真实环境信号加人工兜底才能完成交付。
  evidence: 文章给出三段模型表：静态约束 80 分、沙箱测试 90 分、真实环境 Loop+Human 交付；并强调 Repair Agent 不应重新生成整段代码，反馈不是堆栈而是“哪个 AC 失败、期望什么、实际什么”。
  confidence: medium
  scope: Coding Agent 评测与修复循环设计
  relation: new
  targets: []
  note: 80/90 为作者用于说明天花板的模型化分值，非统一基准。
- key: c3
  kind: conclusion
  statement: 多数团队资源错配：把 70–90% 投入第一段（Prompt/Spec/SDD 工具/编码），第二段（测试套件/沙箱/Repair Loop）和第三段（真实环境评测/人工机制）各不足 5%，但第一段没有 Loop 的天花板约 80 分。
  evidence: 文中给出团队资源分布诊断表：实际 70–90%/<5%/<5%，建议 30%/40%/30%；来源标注为作者做过的团队资源分布诊断。
  confidence: medium
  scope: 作者所接触团队的资源投入诊断
  relation: new
  targets: []
  note: 诊断样本与口径未披露，不应视为行业统计。
- key: c4
  kind: conclusion
  statement: Human-on-the-loop 不是过渡方案而是终态：真实环境中约 80% 是可机读信号（契约测试失败、SLO 异常）可由 Agent 自动修复，约 20% 需要人类判断（业务指标偏离是 bug 还是真实变化）；沙箱 mock 无法覆盖超时、上游异常和突发流量。
  evidence: 文章第 4 节对比第二/三段评测器：信号来源、反馈延迟（秒级→分钟到小时级）与自动化比例（约 100%→约 80%），并称人工判断是终态。
  confidence: medium
  scope: 接近生产环境的 Agent Loop 设计
  relation: new
  targets: []
  note: 比例为作者估计，需按业务验证。
claim_effects:
- key: c1
  relation: new
  claim_id: C-016
  targets: []
- key: c2
  relation: new
  claim_id: C-017
  targets: []
- key: c3
  relation: new
  claim_id: C-018
  targets: []
- key: c4
  relation: new
  claim_id: C-019
  targets: []
open_questions:
- 80/90 分数与 50%×5 retry≈97% 为说明性示例还是实测统计？第三段人工兜底比例与成本如何量化？
---

## 文章速览

- **研究问题 / 背景**：2026 年 6 月 Loop Engineering 成为热词，但团队实践常把“让 Agent 多跑几轮”误当成 Loop。
- **方法与材料**：作者结合 Prompt/Context/Harness/Loop 的概念划分与团队资源分布诊断，提出三阶段 Loop 模型。

## 核心观点与论证

文章把 Loop 放在 Harness 之外：Harness 管权限/沙箱，Loop 管反馈/Eval/兜底。第一段优化 Spec、Context 与编码工具确实能把首轮准确率从约 40% 提到 70%+，但评测器只有静态约束，无法告诉 Agent“写出来后哪里不对”，因此约 80 分封顶；第二段让代码在沙箱跑起来，用测试失败作为梯度，从 80 推到 90；第三段进入真实环境，用契约测试、SLO、业务指标与人工判断处理沙箱无法模拟的超时、上游异常和流量突增。作者还指出 Repair Agent 应区别于编码 Agent，做最小修复而不是重新生成。

## 关键结论、数据与事实

- 三段上限：第一段静态约束约 80；第二段沙箱测试约 90；第三段真实环境+人工兜底完成交付。
- 修复循环要点：Repair Agent 最小改动；反馈具体到 AC 的期望/实际；文中以单次通过率 50%×5 次重试≈97% 说明重试收益（示例）。
- 资源分布：作者诊断多数团队 70–90% 砸在第一段，第二/三段各 <5%；建议向 30/40/30 调整。
- 第三段信号：约 80% 可机读、约 20% 需人类判断，Human-on-the-loop 是终态。

## 对团队 / 业务的启示

AI Coding 提效到一定阶段后，继续加 Prompt/Spec 的收益递减；应投资可重放的测试环境、隔离的 Repair 循环和真实环境评测。给 Agent 的循环反馈不要喂整段日志，而要转成失败用例、期望与实际差异；关键业务变化保留人工判断与审计。

## 局限、争议与待验证

80/90 分、50%×5≈97%、资源分布和 80/20 判断均为作者模型化/诊断数据，不是统一基准或行业统计；文章未给样本、测试环境成本与误修率。真实环境 Loop 的反馈延迟可达小时级，如何避免重复提交或放大故障也未详述。

## 关联阅读

属于 [AI Coding 工程化与度量](../README.md)；可与《SDD 实战下篇》的 Lattice Harness、LoopForge 的定时任务与人工验收、RCA 评测集结论互参。
