---
schema_version: 1
article_uid: meituantech:2026-09-22:9be80dfe
account: meituantech
article_title: MTFM：美团统一推荐基座大模型在外卖多业务场景的落地实践
published_at: '2026-09-22T10:00:00+08:00'
source_url: https://tech.meituan.com/2026/09/22/Meituan-Foundation-Model-for-Recommendation.html
source_kind: official
article_path: accounts/meituantech/articles/2026-09/2026-09-22-mtfm-美团统一推荐基座大模型在外卖多业务场景的落地实践-9be80dfe.md
topic: search-recsys-algorithm
topic_title: 搜索推荐算法与大模型
analyzed_at: '2026-12-15T20:40:00+08:00'
ingested_at: '2026-12-15T20:30:58+08:00'
analyzer: workbuddy-manual-init
summary: MTFM 用异构 Tokenizer、动态掩码与统一训练把多场景推荐精排统一到基座模型；美团外卖多业务订单量提升 2.06%~6.68%，推理成本降低 24%。
key_points:
- 首次在美团外卖多个主要业务实现统一精排模型，探索跨场景推荐 Scaling Law。
- 以异构 Tokenizer+动态掩码解决多场景特征免对齐，用混合注意力和 Target Scale-Up 提升深层网络可扩展性。
- 报告中多个业务订单量提升 2.06%~6.68%，推理成本降低 24%，工作被 KDD 2026 收录。
claims:
- key: c1
  kind: data
  statement: 美团 MTFM 在多个外卖业务统一精排后，业务报告订单量提升 2.06%~6.68%，推理成本降低 24%，相关工作被 KDD 2026 收录。
  evidence: 摘要给出关键词“美团外卖多个业务订单量提升 2.06%~6.68% 不等，推理成本降低 24%”“已被 KDD 2026 收录”。
  confidence: medium
  scope: 美团外卖多业务场景推荐系统
  relation: new
  targets: []
  note: 厂商公开摘要，缺少独立复现与各业务分项口径。
- key: c2
  kind: practice
  statement: MTFM 以异构 Tokenizer 与动态掩码实现多场景特征免对齐，并以混合注意力、Target Scale-Up、User-Level 统一训练与定制算子支撑跨场景推荐基座。
  evidence: 引言及摘要列出三大挑战与对应设计：异构 Tokenizer、动态掩码、混合注意力、Target Scale-Up、User-Level 样本、统一行为序列和定制算子。
  confidence: medium
  scope: 工业推荐系统基座模型
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: 推荐领域 Scaling Law 的下一阶段不是继续单场景堆模型，而是建设跨场景统一基座，让多业务数据、算力与架构复用；同时必须同时约束规模可扩展、场景可延展和架构高效性。
  evidence: 引言明确提出“局限于单场景内部会限制 Scaling Law 上限”，并将挑战总结为 Scalability、Extensibility、Efficiency；MTFM 的提出正是围绕这三项。
  confidence: medium
  scope: 多业务推荐平台
  relation: new
  targets: []
  note: 作者立场与架构判断，业务收益仍需独立复核。
claim_effects:
- key: c1
  relation: new
  claim_id: C-001
  targets: []
- key: c2
  relation: new
  claim_id: C-002
  targets: []
- key: c3
  relation: new
  claim_id: C-003
  targets: []
open_questions:
- 订单提升是线上线下哪类实验的口径？不同场景收益差异与推理成本口径需看论文/技术报告复核。
---

## 文章速览

- **研究问题 / 背景**：美团外卖多个推荐场景长期独立建模，数据、算力和架构无法复用，单场景 Scaling Law 遇到上限。
- **方法与材料**：在 MTGR 基础上提出统一推荐基座大模型 MTFM，报告外卖多个主要业务的落地结果与训练/推理优化。

## 核心观点与论证

作者借用 LLM 基座化路线，提出推荐系统下一阶段要打通跨场景异构性。文章围绕三大约束展开：规模可扩展（参数/数据增大时效果稳定提升）、场景可延展（低成本适配已有或新场景）、架构高效（海量多场景数据下训推成本可接受）。对应做法包括：异构 Tokenizer 与动态掩码让不同场景特征无需强行对齐；混合注意力与 Target Scale-Up 改善深层网络 Scaling；借鉴 LLM 训练稳定性优化；User-Level 训练范式与定制算子控制系统开销。

## 关键结论、数据与事实

- 覆盖场景：美团外卖多个主要业务，目标是首次实现统一精排模型。
- 报告收益：订单量提升 2.06%~6.68% 不等，推理成本降低 24%；工作被 KDD 2026 收录。
- 工程侧：通过统一样本与行为序列、多业务联合训练、训推性能优化支撑基座落地。

## 对团队 / 业务的启示

如果业务存在多个相似但独立的推荐/排序场景，可评估“统一基座 + 少量场景适配”的路线，优先打通共享特征、样本和行为序列；同时从一开始定义跨场景扩展性和推理成本指标，避免模型变大却无法上线。跨场景收益需在各自业务独立 AB，不应只看单一场景。

## 局限、争议与待验证

文章为平台团队技术总结，收益数字缺少实验设计、置信区间和各业务分项；推理成本降低 24% 的成本构成与对比基线未在摘要展开。跨业务共享可能引入负迁移和治理复杂度，线上稳定性与冷启动风险仍需验证。

## 关联阅读

属于新建专题 [搜索推荐算法与大模型](../README.md)；可与美团 SLM 推理引擎、AutoResearch 自进化系统对照。
