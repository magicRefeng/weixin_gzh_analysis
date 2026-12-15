---
schema_version: 1
article_uid: jiagoux:2025-07-11:bb82afb8
account: jiagoux
article_title: OpenAI 无需向量化的RAG新范例：如何构建更高效、更智能的知识问答系统?
published_at: '2025-07-11T22:28:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=MzAwNjQwNzU2NQ%3D%3D&idx=1&mid=2650406672&sn=8a0f378126ee43a1c64477e6ce10af82
article_path: accounts/jiagoux/articles/2025-07/2025-07-11-openai-无需向量化的rag新范例-如何构建更高效-更智能的知识问答系统-bb82afb8.md
topic: architecture-practice
topic_title: 架构设计与工程实践
analyzed_at: '2026-12-16T01:45:00+08:00'
ingested_at: '2026-12-16T01:36:05+08:00'
analyzer: workbuddy-manual-init
summary: OpenAI 示例展示零向量化 Agentic RAG：用百万上下文模型分层筛选长文档并记录思考板，替代向量检索。
key_points:
- 示例以法律 PDF（1194 页、约 93 万 Token）为材料，用 GPT-4.1-mini 的 100 万 Token 上下文读取前 920 页，先大块筛选再逐层细分钻取到段落。
- 流程为文件加载→大块初筛→逐层钻取→Scratchpad 记录思考→用 GPT-4.1 生成最终答案；不使用向量化/embedding。
- 方案价值在避免向量化与保留文档结构，但依赖超长上下文模型、多轮调用成本与截断/定位准确性，仍需评估。
claims:
- key: c1
  kind: practice
  statement: OpenAI 的无向量化 RAG 范例采用 Agentic RAG：加载法律 PDF（1194 页约 93 万 Token），因 GPT-4.1-mini 上下文窗口 100 万 Token 而策略性只读前 920 页；由 GPT-4.1-mini 做大块筛选、逐层钻取细分到最相关段落，并用 Scratchpad 记录选择前的思考，最终由 GPT-4.1 生成答案。
  evidence: 文章“OpenAI 无向量化 RAG 的五大核心环节”列出 Document Loading、模型路由/大块筛选、逐层钻取、Scratchpad、Answer Generation，以及 1194 页/93 万 Token/920 页/GPT-4.1-mini/GPT-4.1 等参数。
  confidence: medium
  scope: OpenAI 示例（法律文档问答）
  relation: new
  targets: []
  note: 转述自 OpenAI 示例，未给完整评测。
- key: c2
  kind: viewpoint
  statement: 该方案用长上下文模型的多轮筛选替代 embedding 与向量库，减少向量化管线并保留文档结构；但依赖超长上下文能力，需要对文档做截断（92 万 Token 文档只读 920 页），且多轮模型调用带来成本与延迟，回答质量需与向量 RAG 对比验证。
  evidence: 文章描述方案核心是模拟人类阅读、零向量化 Agentic RAG，并说明截断避免超限与逐层筛选流程；文中未给出与向量 RAG 的量化对比。
  confidence: medium
  scope: 长上下文知识问答/RAG 架构选型
  relation: new
  targets: []
  note: 缺少准确率、成本、延迟数据。
claim_effects:
- key: c1
  relation: new
  claim_id: C-015
  targets: []
- key: c2
  relation: new
  claim_id: C-016
  targets: []
open_questions:
- 该示例在多少问答样本上验证？与向量 RAG 的准确率/成本对比未给出。
---

## 文章速览

- **研究问题 / 背景**：RAG 常用向量化检索，但 OpenAI 展示了一个无需向量化的新范例，如何构建、流程是什么？
- **方法与材料**：作者介绍 OpenAI 法律知识问答示例（TBMP 文档），拆解其五个环节与模型选择。

## 核心观点与论证

传统 RAG 把文档切块并向量化，用户提问时先检索最相关片段再交给 LLM 回答；好处是从海量文档中只取相关片段，避免整本手册塞入上下文导致成本高或“读了后面忘了前面”。OpenAI 示例改为零向量化 Agentic RAG：先加载长 PDF，由于模型上下文 100 万 Token 限制只取前 920 页；用便宜的 GPT-4.1-mini 在超大块中初筛相关内容，再逐轮对选中内容继续切割、让模型挑选更相关部分，直到定位到段落级；筛选前要求模型思考并写入 Scratchpad；最后把确定的相关段落与问题交给更强的 GPT-4.1 生成答案。作者认为这模拟了人类阅读与逐层查找的方式。

## 关键结论、数据与事实

- 数据：PDF 1194 页、约 93 万 Token；上下文上限 100 万 Token；实际读取前 920 页。
- 模型分工：GPT-4.1-mini 长上下文低成本做初筛/钻取；GPT-4.1 负责最终答案。
- 五大环节：文件加载、大块筛选、逐层钻取、Scratchpad、答案生成。
- 未给准确率、召回率、Token 成本与延迟对比。

## 对团队 / 业务的启示

若知识库文档极长、结构清晰且任务问答需要保留上下文结构，可评估“长上下文分层筛选”作为向量 RAG 补充或替代；但需先确认模型上下文成本可接受、文档能有效分块/定位。工程上应保留文档结构、记录筛选轨迹并做回归评测，不能因示例效果炫酷就直接替换现有检索管线；可考虑与向量检索/关键词检索混合。

## 局限、争议与待验证

文章是对 OpenAI 示例的二次解读，未提供独立评测；方案把 92 万 Token 文档截断到前 920 页，说明长上下文方案仍有超限/漏读风险。多轮调用成本与延迟、文档结构解析质量、答案可追溯性都需验证；对超大规模知识库仍可能不可行。

## 关联阅读

属于 [架构设计与工程实践](../README.md)；属于 RAG/大模型应用架构方向，可与 LLM 应用专题中知识库/评测文章互参。
