---
schema_version: 1
article_uid: alitech:2026-12-10:58a3a402
account: alitech
article_title: 可规模化的 Verifier 是 RSI 的核心：通过实战讲述如何使用形式化验证与 Critic Model 驾驭 Agent Swarm（纯干货）
published_at: '2026-12-10T18:01:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg4NTczNzg2OA%3D%3D&idx=1&mid=2247513085&sn=acd5d6c73c3f82b7c5191a9ab3b4fe75
article_path: accounts/alitech/articles/2026-12/2026-12-10-可规模化的-verifier-是-rsi-的核心-通过实战讲述如何使用形式化验证与-critic-58a3a402.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-15T20:10:00+08:00'
ingested_at: '2026-12-15T19:55:41+08:00'
analyzer: workbuddy-manual-init
summary: 模型权重固定的前提下，RSI 的真正载体是外围工程系统；可规模化的 Verifier/Critic 是把算力转为有效改进的关键。
key_points:
- 不直接训练模型时，RSI 的递归发生在规则、验证脚本、评测工具与实验台账。
- 方案生成与实验执行并行后，识别问题、验证改进的 Critic 能力必须同步扩展。
- 作者实践显示外围规则与校验代码增长至近万行，维护复杂度显著。
claims:
- key: c1
  kind: conclusion
  statement: 企业绝大多数团队不训练基础模型，模型权重固定时 RSI 只能落在模型外围的工程系统：本轮沉淀的形式化规则、验证脚本、评测工具与实验台账改变下一轮的问题发现、实验和裁定方式。
  evidence: 作者基于过去三个月工程实践提出：权重固定时，真正能自我改进的载体是模型外围工程系统；RSI 的关键在于递归，让本轮沉淀的新能力与新工具反作用于系统自身。
  confidence: medium
  scope: 使用固定基础模型的算法/工程团队
  relation: new
  targets: []
  note: 经验性框架，缺少对照实验量化。
- key: c2
  kind: conclusion
  statement: 可规模化 Critic/Verifier 是 RSI 的核心瓶颈：当方案生成与实验执行可大规模并行时，系统识别问题与验证改进的能力必须同步扩展，否则新增算力难以转化为有效改进。
  evidence: 文中在宽裕算力预算的三个问题中，明确指出“可扩展的 Critic 是新增算力持续转化为有效改进的核心”；标题强调通过形式化验证与 Critic Model 驾驭 Agent Swarm。
  confidence: medium
  scope: Agent Swarm 自迭代研发系统
  relation: new
  targets: []
  note: 作者立场；说明文为飞机上整理的长文，未给出完整基准。
- key: c3
  kind: data
  statement: 随着自我改进规则持续补充，作者实践中的外围规则与校验代码增长到近万行，构成显著的工程资产与维护复杂度。
  evidence: 文中提到规则增加后外围规则与校验代码增长到近万行，并强调这些形式化规则、验证脚本、评测工具与实验台账必须直接约束下一轮迭代。
  confidence: medium
  scope: 作者过去三个月的工程实践
  relation: new
  targets: []
  note: 具体项目未具名，无法复核。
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
- 可扩展 Verifier 的具体架构与失败案例是什么？近万行规则/校验代码的维护成本是否可摊薄？
---

## 文章速览

- **研究问题 / 背景**：在基础模型权重不变的前提下，RSI（递归自我改进）是否仍能指导研发，以及如何落地。
- **方法与材料**：作者近三个月将系统自迭代想法投入工程实践后的长文总结，涉及形式化验证、Critic Model、Agent Swarm 与实验台账。

## 核心观点与论证

文章指出多数工程团队并不训练大模型，模型每周忘记的边界条件不会因新开会话而改变。因此有效的“自我改进”不在权重，而在外围工程系统：把验证通过的形式化规则、脚本、工具和实验记录保存下来，约束下一轮的问题发现与实验方式。随着方案生成与执行可并行，新的瓶颈变成“谁来判断方案好坏”，即可扩展的 Critic/Verifier。作者认为把这层能力规模化，才能把更多算力转为有效改进。

## 关键结论、数据与事实

- 关键公式化判断：权重固定时，可递归改进的载体是外围工程系统。
- 核心瓶颈：可扩展的 Critic/Verifier。
- 复杂度事实：规则与校验代码增长到近万行，说明该路径需要严肃的资产治理。

## 对团队 / 业务的启示

不要把“让 Agent 自我改进”理解成改模型；对一般研发团队，更现实的是建立可执行的验证资产库（测试、规则、静态检查、实验台账），并让每一轮失败都回写成可复用约束。同时要预留维护这些资产的成本，否则规则膨胀会变成新负担。

## 局限、争议与待验证

文章是个人阶段性实践总结，未给出完整实验设计、基线对比或任务成功率；具体规则近万行的维护成本与收益是否匹配未量化。Agent Swarm 与形式化验证仍依赖领域可形式化程度。

## 关联阅读

与 [Agent 工程化与上下文工程](../README.md) 的评测、验证与上下文结论相关；可与阿里 RCA Agent 评测集实践互参。
