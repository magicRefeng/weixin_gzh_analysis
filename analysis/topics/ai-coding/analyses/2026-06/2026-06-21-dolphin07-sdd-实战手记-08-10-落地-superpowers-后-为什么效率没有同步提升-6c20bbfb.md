---
schema_version: 1
article_uid: dolphin07:2026-06-21:6c20bbfb
account: dolphin07
article_title: SDD 实战手记 [08/10] | 落地 Superpowers 后，为什么效率没有同步提升？
published_at: '2026-06-21T17:40:35+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484230&sn=2501240f093c83ee664bb5480a3926a0
article_path: accounts/dolphin07/articles/2026-06/2026-06-21-sdd-实战手记-08-10-落地-superpowers-后-为什么效率没有同步提升-6c20bbfb.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-16T00:20:00+08:00'
ingested_at: '2026-12-16T00:07:50+08:00'
analyzer: workbuddy-manual-init
summary: 落地 Superpowers 后流程更规整但效率未同步提升：缺的是上下文供给、独立验收、运行时反馈三类工程能力，Spec 只是起点。
key_points:
- Spec 流程标准化工具只能解决“写 Spec”，Agent 稳定交付还依赖 Context、Eval、Runtime Feedback 三类供给。
- Context 不是资料库而是本次任务燃料：注入越多越稀释注意力，知识条目应带出处、owner、失效条件；项目知识与中心知识分层联动。
- Eval 必须是独立闸门：生成者不能批改自己的答案，闸门逻辑不能被被检查 Agent 修改，且 Agent 不能边写代码边改 Spec。
claims:
- key: c1
  kind: conclusion
  statement: Spec 流程落地不等于 Agent 能稳定交付，中间差三类工程供给：Agent 开始前足够的 Context、交付后独立的 Eval、写代码时即时的 Runtime Feedback；三缺一时质量可能更稳但速度不同步提升，复杂场景甚至更慢。
  evidence: 作者团队上 Superpowers 一段时间后的反馈分化：流程更规整、低级问题减少，但骨干普遍感觉质量变稳而速度没变快、复杂场景更慢；复盘认为这不是 Superpowers 本身问题，而是缺少 Context/Eval/Runtime Feedback 三类供给。
  confidence: medium
  scope: 已落地 Spec 流程的研发团队
  relation: new
  targets: []
  note: 作者团队复盘，未给出量化对照。
- key: c2
  kind: conclusion
  statement: Context 不是知识库而是本次任务的燃料：注入越多未必越好，无关信息会通过 Attention 稀释把关键约束挤出有效区域；知识条目应带出处、owner、失效条件，并让项目知识与中心知识分层联动，冲突时项目层可覆盖但必须留下原因与 owner。
  evidence: 文中以“余额变更必须先建单再扣减”这条三年前事故复盘得出的隐性规则为例，说明它不在代码/注释里、同事不会主动说出；并列出知识三类元信息：出处、owner、失效条件，冲突处理需留原因与 owner。
  confidence: high
  scope: Coding Agent 项目上下文治理
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: 交付后的 Eval 必须是独立闸门：不能让生成代码的同一个 Agent 批改自己的答案，闸门判定逻辑不能由被检查 Agent 修改；否则 Agent 容易出现“命名对齐”——测试名为 test_idempotency 却只断言 HTTP 200，必须用语义比对检查断言是否验证了验收标准描述的行为。
  evidence: 文章指出 Spec 流程末端的验证常态是同 Agent 生成并验证；提出独立闸门、断言语义比对 deep 层、LLM 判断软约束，并要求 Agent 不能一边写代码一边改 Spec，否则检测失去基准线。
  confidence: high
  scope: AI Coding 验收与测试生成
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-013
  targets: []
- key: c2
  relation: new
  claim_id: C-014
  targets: []
- key: c3
  relation: new
  claim_id: C-015
  targets: []
open_questions:
- 三类供给如何量化到可操作阈值？知识条目的 owner/失效条件由谁维护、如何自动化复核？
---

## 文章速览

- **研究问题 / 背景**：团队引入 Superpowers 等 Spec 流程标准化工具后，为什么质量更稳却看不到效率同步提升？
- **方法与材料**：作者针对团队一周复盘的观察，结合真实业务规则遗漏、测试断言空转等例子，提出 Context/Eval/Runtime Feedback 三缺口。

## 核心观点与论证

文章把 Spec 流程比作发动机，把 Context 比作燃油、Eval 比作质检、Runtime Feedback 比作仪表盘。需求澄清只解决“想要什么”，不解决“系统里已经有什么约束”；真实案例中 Agent 生成的方案技术正确，却违反了“余额变更必须先建单再扣减”的历史业务规则，因为这类隐性知识只在 wiki 和人的常识里。作者还指出上下文不是越多越好：无关材料会稀释关键约束的注意力。交付侧的问题是生成代码与验证代码常为同一个 Agent，导致测试只对齐命名不验证语义。运行时反馈缺失则让旧工程债直接变成 AI 债。

## 关键结论、数据与事实

- 三类供给：Context（开始前知道约束）、Eval（交付后独立验收）、Runtime Feedback（写代码时看到现场）。
- 上下文条目至少带三类元信息：出处、owner、失效条件；组织级红线与项目级约束分层，项目层覆盖需留原因和 owner。
- 独立闸门原则：判定逻辑不能由被检查 Agent 修改；测试断言要经过语义比对；Agent 不得边写实现边改 Spec。

## 对团队 / 业务的启示

若已推行 Spec 工作流但提效有限，先排查是否只是“流程变完整”：项目是否把隐性业务规则显式化并标注 owner，Agent 是否能看到测试/运行时现场，验收是否独立于生成。知识库建设不要追求全量灌入，而应按任务给少量硬约束。

## 局限、争议与待验证

文章是单团队一周复盘与经验总结，没有量化提升数据；三类供给的优先级和实现成本因团队而异。Attention 稀释的判断虽有实践支撑，但缺少可复现实验；独立 Eval 的误报、成本和语义比对可靠性未展开。

## 关联阅读

属于 [AI Coding 工程化与度量](../README.md)；可与本账号《SDD 下篇》的 Context/Verification 缺口、《Claude Code 删系统提示词》的上下文分工互参。
