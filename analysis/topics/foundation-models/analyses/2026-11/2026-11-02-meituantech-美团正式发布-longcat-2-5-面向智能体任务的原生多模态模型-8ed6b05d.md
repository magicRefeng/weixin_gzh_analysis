---
schema_version: 1
article_uid: meituantech:2026-11-02:8ed6b05d
account: meituantech
article_title: 美团正式发布 LongCat-2.5：面向智能体任务的原生多模态模型
published_at: '2026-11-02T10:00:00+08:00'
source_url: https://tech.meituan.com/2026/11/02/Meituan-LongCat-2.5.html
source_kind: official
article_path: accounts/meituantech/articles/2026-11/2026-11-02-美团正式发布-longcat-2-5-面向智能体任务的原生多模态模型-8ed6b05d.md
topic: foundation-models
topic_title: 基础大模型与前沿研究
analyzed_at: '2026-12-15T20:40:00+08:00'
ingested_at: '2026-12-15T20:31:00+08:00'
analyzer: workbuddy-manual-init
summary: 美团发布面向长程智能体任务的原生多模态模型 LongCat-2.5：总参数 1.6 万亿、每 token 激活约 480 亿，强化原生视觉理解与智能体编程能力。
key_points:
- 总参数 1.6 万亿、激活约 480 亿/token；长序列训练加入更多长程轨迹并做大规模长程强化学习。
- 视觉信号表示为多层级离散 token，与文本统一输入主干模型，支持 Visual Coding、创意设计和 3D。
- 基础设施针对国产算力优化长上下文训练与 W4A4 推理、训推数值一致性与长上下文 rollout。
claims:
- key: c1
  kind: data
  statement: 美团正式发布 LongCat-2.5：总参数量 1.6 万亿、每 token 激活约 480 亿，面向长程智能体任务，强化原生视觉理解与智能体编程能力。
  evidence: 官方发布正文首段给出上述参数与定位，并称长序列训练加入更多长程轨迹数据、大规模长程强化学习提升复杂代码库开发和完整项目构建等端到端工程能力。
  confidence: medium
  scope: 美团 LongCat-2.5 发布说明
  relation: new
  targets: []
  note: 厂商自报参数与能力描述。
- key: c2
  kind: practice
  statement: LongCat-2.5 把视觉信号表示为多层级离散 token，使主干模型以统一 token 形式处理视觉和文本输入，从而支持 Visual Coding、创意设计和 3D 任务。
  evidence: 正文说明原生视觉理解能力来自多层级离散 token 设计与原生分辨率视觉离散化、离线预处理、与主干联合学习的视觉 embedding。
  confidence: medium
  scope: 多模态基础模型设计
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: 为支撑长程强化学习，美团在国产算力上优化长上下文训练、W4A4 推理、训推数值一致性与长上下文 rollout；模型数据链路还包括数据合成、环境构建和跨 Harness 混合训练，并把真实 Agent 失败轨迹转成可复现训练任务。
  evidence: 正文在发布介绍中列出这些基础设施与训练链路，并在目录中设“大规模智能体强化学习”“国产算力上的长上下文训练”“W4A4 高效推理”等章节。
  confidence: medium
  scope: 美团大模型训练基础设施
  relation: new
  targets: []
  note: 细节能力与 throughput 数字未在摘要展开。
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
- 模型评测条件、对比基线与实际长程任务稳定性需看完整技术报告；厂商发布数据缺少独立复现。
---

## 文章速览

- **研究问题 / 背景**：面向长程智能体任务的原生多模态模型需要同时处理长序列轨迹、工具/代码库环境与视觉输入。
- **方法与材料**：美团 LongCat-2.5 的发布说明，包括视觉表征、大规模智能体强化学习、训练基础设施与对比评测看板。

## 核心观点与论证

文章把 LongCat-2.5 定位为“面向长程智能体任务的原生多模态模型”：一方面增加长程轨迹数据并做大规模长程 RL，把真实 Agent 失败轨迹转为可复现、可验证的任务；另一方面将视觉信号离散为多层级 token，使主干模型统一处理视觉和文本。训练侧强调跨 Harness 混合训练、数据合成与环境构建；基础设施侧针对国产算力优化长上下文训练与 W4A4 推理，并处理训推数值一致性和长上下文 rollout。

## 关键结论、数据与事实

- 模型规模：1.6T 总参数，约 48B 激活/token。
- 关键能力：复杂代码库开发、完整项目构建等长程任务，Visual Coding、创意设计、3D；原生视觉理解。
- 评测评测对比了 GPT-5.5、GPT-5.6-Sol、Claude-Opus-4.8、Claude-Opus-5 等模型（厂商自选基准）。

## 对团队 / 业务的启示

若团队需要长程代码/多模态 Agent，可关注其长程轨迹数据和失败轨迹回灌思路：真正可训练的不是成功答案，而是可复现的失败环境与验证。视觉 token 统一化也提示多模态任务可以用同一主干建模。选型时应看自部署成本、上下文长度、工具/环境兼容性，而不是只看发布榜。

## 局限、争议与待验证

发布文为厂商宣传材料，基准选择、提示词/工具配置和数据污染控制未在摘要完整披露；1.6T 总参模型的实际部署门槛高，国产算力推理优化效果需第三方复现。长程自主任务成功率与线上稳定性需独立评测。

## 关联阅读

新建专题 [基础大模型与前沿研究](../README.md)；可与美团 LongCat-2.5 开源实践、EMNLP 论文精选互参。
