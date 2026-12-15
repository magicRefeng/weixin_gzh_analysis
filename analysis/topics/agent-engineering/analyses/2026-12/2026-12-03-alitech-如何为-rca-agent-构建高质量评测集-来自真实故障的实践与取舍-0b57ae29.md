---
schema_version: 1
article_uid: alitech:2026-12-03:0b57ae29
account: alitech
article_title: 如何为 RCA Agent 构建高质量评测集？——来自真实故障的实践与取舍
published_at: '2026-12-03T18:01:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg4NTczNzg2OA%3D%3D&idx=1&mid=2247512998&sn=cae5a3f85d54b8d7b6d8cbefa14e3eae
article_path: accounts/alitech/articles/2026-12/2026-12-03-如何为-rca-agent-构建高质量评测集-来自真实故障的实践与取舍-0b57ae29.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-15T20:10:00+08:00'
ingested_at: '2026-12-15T19:55:42+08:00'
analyzer: workbuddy-manual-init
summary: RCA Agent 的改进不能靠单测或“Agent 说完成”证明，必须把真实故障做成可重复评测集，并以其可靠性决定权限边界。
key_points:
- 工具接入成功、单测通过、Agent 宣布完成，不能证明故障研判变好。
- 真实故障可沉淀为可重复案例，使不同模型/提示词/工具版本在相同条件下比较。
- 评测集可靠性可决定从“给建议”到“执行操作”的放权范围。
claims:
- key: c1
  kind: conclusion
  statement: 证明 RCA Agent 改动有效，必须在真实故障构成的评测集上比较研判结果；工具接入成功、单测通过或 Coding Agent 宣布完成都不能直接证明业务判断变好。
  evidence: 文中指出接口调用成功、单测通过只能证明部分实现符合要求；Agent 是否查到正确对象、区分症状与原因、建议是否有用，需要放到具体故障中检验，并把真实故障沉淀为可重复案例。
  confidence: high
  scope: RCA / 故障研判 Agent
  relation: new
  targets: []
  note: ''
- key: c2
  kind: practice
  statement: RCA 评测集可借鉴 Coding 的“固定环境—可重复验证—失败再修改”闭环，使不同模型、提示词、工具和 Agent 版本在相同条件下可比；它也可成为 Agent 从给建议走向执行操作的放权依据。
  evidence: 文中引用 coding 反馈闭环，以及 Google SRE IRM-Analyzer 将故障人工处置整理为评测数据并区分 Bronze/Gold：Agent 只有在专家核验的 Gold 数据上持续可靠，才被授予写操作权限。
  confidence: medium
  scope: 企业运维 RCA Agent 评测
  relation: new
  targets: []
  note: 引用外部实践，文中未给出本团队量化结果。
claim_effects:
- key: c1
  relation: new
  claim_id: C-016
  targets: []
- key: c2
  relation: new
  claim_id: C-017
  targets: []
open_questions:
- 评测集的构建与标注成本如何控制？RCA 评测与真实线上故障分布漂移如何应对？
---

## 文章速览

- **研究问题 / 背景**：RCA Agent 接入工具、改提示词或换模型后，如何证明它真的让故障研判变好。
- **方法与材料**：基于真实故障的评测集建设经验总结，讨论目标设定、评测集取舍、Judge 校准与流程。

## 核心观点与论证

文章认为普通 Coding 的验证方式不足以评价 RCA Agent：代码能跑、单测通过、Agent 声称完成都不等于故障分析正确。需要把真实故障沉淀为可重复执行的案例，像 Coding 拥有固定代码版本和测试断言一样，让不同模型、提示词、工具和 Agent 版本在相同场景下比较。更进一步，当 Agent 从“给建议”走向“执行操作”，评测可靠性应决定其权限范围；文章引用 Google SRE 的 Bronze/Gold 数据分级经验，只有通过专家核验的 Gold 数据上持续可靠，才适合授予写权限。

## 关键结论、数据与事实

- 评测评判对象：是否查到正确对象、能否区分症状与原因、建议是否有用，而不仅是接口成功或单测通过。
- 方法论借鉴：固定案例/版本→重复执行→对比→失败再迭代。
- 原文提到但未展开数据：Google SRE IRM-Analyzer 的 Bronze/Gold 评测数据与写权限分级。

## 对团队 / 业务的启示

建设 RCA Agent 前先建设 20–50 个可重复的真实故障样本和统一判定标准；把工具调用成功率与业务研判正确率分开看。若未来要授予 Agent 写操作权限，应以评测表现为门槛逐步放权，并在权限之外保留审计与回滚。

## 局限、争议与待验证

文章偏方法论，未给出本团队评测集的规模、构建成本、Judge 一致性数据或线上收益；外部案例的权限分级细节也有限。真实故障长尾且分布漂移，离线评测可能滞后。

## 关联阅读

与 [Agent 工程化与上下文工程](../README.md) 的评测、验证闭环结论一致；可与阿里 Verifier/RSI 实践、美团 Agent 评测白皮书互参。
