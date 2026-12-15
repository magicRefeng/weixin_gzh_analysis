---
schema_version: 1
article_uid: meituantech:2026-11-18:3008f1dd
account: meituantech
article_title: EMNLP 2026 | 美团技术团队学术论文精选
published_at: '2026-11-18T10:00:00+08:00'
source_url: https://tech.meituan.com/2026/11/18/Papers-EMNLP-2026.html
source_kind: official
article_path: accounts/meituantech/articles/2026-11/2026-11-18-emnlp-2026-美团技术团队学术论文精选-3008f1dd.md
topic: foundation-models
topic_title: 基础大模型与前沿研究
analyzed_at: '2026-12-15T20:40:00+08:00'
ingested_at: '2026-12-15T20:31:02+08:00'
analyzer: workbuddy-manual-init
summary: 美团 2026 年有 20 余篇论文被 EMNLP 收录，本文精选 12 篇主会长文，覆盖推理框架、策略优化、评估框架、强化学习、记忆框架、数据合成与长上下文等方向。
key_points:
- 2026 年美团 20 余篇论文被 EMNLP 2026 收录，精选 12 篇主会长文分享。
- 覆盖推理框架、策略优化、评估框架、强化学习、记忆框架、自适应训练、语义标签、数据合成、统计框架、奖励模型等。
- 例：LTS-Agent 把流式语音 Agent 的“何时思考”与“如何增量推理”分开，用语义触发与增量推理改善延迟-精度权衡。
claims:
- key: c1
  kind: data
  statement: 美团技术团队 2026 年有 20 余篇论文被 EMNLP 2026 收录，从中精选 12 篇主会论文（Long Paper）公开分享。
  evidence: 正文开篇给出收录数量与精选数量，并列出 12 篇论文标题。
  confidence: high
  scope: 美团 2026 年 EMNLP 录用情况
  relation: new
  targets: []
  note: ''
- key: c2
  kind: practice
  statement: 精选论文覆盖推理框架、策略优化、评估框架、强化学习、记忆框架、自适应训练框架、语义标签、数据合成框架、统计框架、奖励模型等方向，反映团队研究面横跨模型训练与 Agent 系统能力。
  evidence: 引言列出论文覆盖的十个技术方向；目录列出 12 篇论文题目。
  confidence: high
  scope: 论文合集范围
  relation: new
  targets: []
  note: ''
- key: c3
  kind: fact
  statement: 其中 LTS-Agent 将流式语音 Agent 的“何时思考”和“如何增量推理”解耦，用语义触发与增量推理替代机械分段/投机生成；论文报告在 VERA、Spoken-MQA、BigBenchAudio 及自建基准上比串行级联和既有流式策略实现更优的准确率-延迟-效率权衡。
  evidence: 论文简介与“实验表明”句子给出方法与基准名称；属于作者报告的单篇结果。
  confidence: medium
  scope: 单篇论文自报实验
  relation: new
  targets: []
  note: 未读原文，具体数值未列；不能外推到所有语音 Agent。
- key: c4
  kind: conclusion
  statement: 这篇公众号文章是 12 篇不同方向论文的摘要合集，不是统一模型、数据与指标下的横向评测；适合作为研究地图，具体方法有效性和可复现性必须回到各论文实验条件核对。
  evidence: 12 篇题目与摘要覆盖不同任务、模型和评测基准，文中仅逐篇简介，无统一对比实验。
  confidence: high
  scope: 技术内容判读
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
- key: c4
  relation: new
  claim_id: C-010
  targets: []
open_questions:
- 合集各论文实验条件不同，不能作为统一横向排名；具体方法与数据需读原论文。
---

## 文章速览

- **研究问题 / 背景**：汇总美团技术团队 2026 年被 EMNLP 2026 录用的论文，展示团队在 NLP/多模态/Agent 方向的研究布局。
- **方法与材料**：从 20 余篇录用论文中精选 12 篇主会长文，逐篇给出题目、论文下载和简介。

## 核心观点与论证

文章本身不是单一研究，而是一张研究地图。12 篇论文覆盖：流式语音 Agent 的 Listen-Think-Speak 框架、自验证强化学习、指令跟随评测、内在化强化学习、基于策略的蒸馏增强、工具集成多轮 RL、情景记忆与参数化记忆互补、个性化过程监督、多跳多工具数据合成、函数连续变量统计估计、快慢思考奖励模型、长上下文 Gated Delta Networks 等。以 LTS-Agent 为例，它把“何时思考”和“如何增量推理”拆开，用动态语义触发代替机械分段，目标是在实时语音交互中同时降低延迟和保持语义完整性。

## 关键结论、数据与事实

- 收录：20 余篇 EMNLP 2026 论文，精选 12 篇主会 Long Paper。
- 方向：推理、RL、评测、记忆、蒸馏、数据合成、奖励模型、长上下文等。
- 单篇示例：LTS-Agent 在 VERA、Spoken-MQA、BigBenchAudio 与自建基准上报告优于串行级联与既有流式策略的准确率-延迟-效率权衡（作者报告）。

## 对团队 / 业务的启示

可把这篇当“研究雷达”：团队正在关注过程监督、记忆、RL 训练和工具集成，而非只做模型规模。对业务团队，值得追踪的是记忆与过程奖励、工具集成 RL 等与企业 Agent 评测直接相关的方向；具体采用前应读原论文并复现关键实验。

## 局限、争议与待验证

文章是论文合集，各篇任务、数据集、模型基线和指标口径不统一，不能用来比较哪篇更强；公众号简介省略了大量实验条件与局限。部分研究方向仍属学术探索，距离生产落地需要工程验证。

## 关联阅读

与 [基础大模型与前沿研究](../README.md) 的 LongCat 2.5 训练链路相关；可与 Agent 工程化专题的评测/记忆/RL 文章互参。
