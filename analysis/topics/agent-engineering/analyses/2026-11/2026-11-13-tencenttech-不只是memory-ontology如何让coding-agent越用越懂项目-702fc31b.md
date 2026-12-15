---
schema_version: 1
article_uid: tencenttech:2026-11-13:702fc31b
account: tencenttech
article_title: 不只是Memory：Ontology如何让Coding Agent越用越懂项目？
published_at: '2026-11-13T17:36:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=MjM5ODYwMjI2MA%3D%3D&idx=1&mid=2649808188&sn=9493b80e2a1e4c6ab409e77f2ac57584
article_path: accounts/tencenttech/articles/2026-11/2026-11-13-不只是memory-ontology如何让coding-agent越用越懂项目-702fc31b.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-15T20:10:00+08:00'
ingested_at: '2026-12-15T19:55:41+08:00'
analyzer: workbuddy-manual-init
summary: 项目理解需要本体表达共同语义、RSI 用执行反馈改进流程、Memory 复用知识，三者分工不能混为一谈。
key_points:
- 本体不直接验证数据，而是明确项目概念、关系与成立条件。
- “订单已完成”等语义依赖对象、关系、条件与版本，不能靠文本相似度推断。
- 团队在内部研发 Loop 中尝试三层项目知识，目标是减少重新理解与重复错误；收益仍待量化。
claims:
- key: c1
  kind: conclusion
  statement: Coding Agent 熟悉项目需要同时解决“如何表达项目语义”和“如何用执行反馈改进后续任务”两个问题：本体负责共同语义模型，RSI 负责以执行反馈改进研发流程，Memory 负责知识保存与复用。
  evidence: 文章开篇明确区分两个问题，并说明本体、RSI、Memory 分别从知识表达、反馈改进、知识保存复用提供思路，最终目标是让 Agent 少重新理解项目、少犯团队已弄明白的错误。
  confidence: high
  scope: AI Coding / 项目级 Agent
  relation: new
  targets: []
  note: ''
- key: c2
  kind: conclusion
  statement: 业务概念不能靠文本相似度替代：同一句“订单完成”在不同系统可能对应支付、出库或签收，必须用对象、关系、条件和适用范围显式建模；同时本体表达规则不等于确认实际数据满足规则，后者仍需查询数据与检查。
  evidence: 文中用订单与发货单的拆单/签收条件说明语义差异，指出 OWL 2 提供类/属性/公理表达，SHACL 可做约束验证，数据库 Schema/知识图谱/RAG/本体各有侧重；并强调“表达规则”与“确认数据满足规则”是两件事。
  confidence: high
  scope: 企业业务知识建模与项目知识治理
  relation: new
  targets: []
  note: ''
- key: c3
  kind: viewpoint
  statement: 作者团队在内部研发 Loop 中尝试按三层组织项目知识，并结合本体、Memory 与 RSI，使后续任务能复用已确认知识并减少重复错误，但具体量化收益尚待验证。
  evidence: 文章第 4 节标题为“我们的实践：在研发 Loop 中组织三层项目知识”，并在开篇把落点定为能否少花重新理解项目的时间、少犯团队已经弄明白的错误；全文未给出完整对照实验。
  confidence: medium
  scope: 作者所属团队的内部研发实践
  relation: new
  targets: []
  note: 实践框架与初步总结，缺少量化数据。
claim_effects:
- key: c1
  relation: new
  claim_id: C-010
  targets: []
- key: c2
  relation: new
  claim_id: C-011
  targets: []
- key: c3
  relation: new
  claim_id: C-012
  targets: []
open_questions:
- 三层项目知识在真实任务中的评测结果如何？本体建模与维护成本是否低于其收益？
---

## 文章速览

- **研究问题 / 背景**：通用模型有代码与推理能力，但不了解特定项目的概念、约定和历史；如何让 Coding Agent 越用越懂项目。
- **方法与材料**：文章从本体、Memory、RSI 三个概念切入，结合作者在研发 Loop 中组织项目知识的实践讨论。

## 核心观点与论证

作者把“懂项目”拆成两个问题：一是如何表达项目知识，使模型知道大家说的是什么；二是如何利用执行反馈使后续任务受益。本体解决共同语义，RSI 通过执行反馈改进系统，Memory 保存并复用知识。文中以订单/发货单为例：是否完成、拆单规则、签收条件必须显式建模并带上范围；两句话表面相似不等于同一结论。作者也区分了规则表达与数据验证：本体定义规则，但当前数据是否满足规则还要靠查询与检查（如 SHACL、程序测试）。

## 关键结论、数据与事实

- 定义与边界：OWL 2 可表达类、属性与逻辑公理，SHACL 做图数据约束；数据库 Schema、知识图谱、RAG 与本体职责不同。
- 业务例：订单完成的标准可能是支付、出库或签收；拆单时“一张发货单已签收”不等同于“整个订单已完成”。
- 实践：在内部研发 Loop 中组织三层项目知识，目标为降低重复理解与重复错误，收益尚未量化。

## 对团队 / 业务的启示

对于长期项目，值得建立“业务对象/关系/规则及版本”的项目本体，并在任务开始前按需加载，而不是让 Agent 从零读代码猜业务口径。Memory 应复用已确认知识，RSI 则是另一层：把每次失败回写成规则、检查或测试。两类机制不要混成一份聊天记录。

## 局限、争议与待验证

文章概念密度高、实践细节少，缺少可复核的评测和成本数据。本体一旦维护滞后会制造新噪声；由谁审批本体变更、如何衡量“少犯错误”都待回答。

## 关联阅读

与 [Agent 工程化与上下文工程](../README.md) 中上下文、记忆和工具结论相关；可与美团搜索运营本体、美团 AIDE 语义层互参。
