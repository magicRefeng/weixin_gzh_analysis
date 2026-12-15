---
schema_version: 1
article_uid: meituantech:2026-11-10:e4bd8ff8
account: meituantech
article_title: 美团 LongCat-2.5 正式开源：从看见，到抵达
published_at: '2026-11-10T10:00:00+08:00'
source_url: https://tech.meituan.com/2026/11/10/Meituan-LongCat-2.5-Open-Source.html
source_kind: official
article_path: accounts/meituantech/articles/2026-11/2026-11-10-美团-longcat-2-5-正式开源-从看见-到抵达-e4bd8ff8.md
topic: foundation-models
topic_title: 基础大模型与前沿研究
analyzed_at: '2026-12-15T20:40:00+08:00'
ingested_at: '2026-12-15T20:31:01+08:00'
analyzer: workbuddy-manual-init
summary: 美团以 MIT 协议开源 LongCat-2.5，支持商用部署与二次训练；模型 1.6T 总参、48B 激活、支持百万 token 上下文，并用长程轨迹、partial rollout 异步 RL 与失败任务回灌提升长程 Agent 能力。
key_points:
- MIT 协议开源，支持商用推理部署与二次训练，无需额外授权；总参 1.6T、激活 48B、百万上下文。
- 长程能力来自整条训练链路：长程轨迹、真实 Agent 失败任务、partial rollout 异步 RL、动态过采样与梯度校正。
- 训练约束包括断网、清除 git 历史、LLM judge 监督，抑制重复思考和工具调用；面向国产算力芯片做模型/部署协同优化。
claims:
- key: c1
  kind: fact
  statement: 美团正式开源 LongCat-2.5，采用 MIT 协议，支持商用推理部署与二次训练且无需额外授权；模型总参数 1.6 万亿、每 token 激活约 480 亿、支持一百万上下文。
  evidence: 官方开源公告首段及摘要给出许可、参数和上下文长度。
  confidence: high
  scope: 美团 LongCat-2.5 开源许可与模型规格
  relation: new
  targets: []
  note: 参数口径以美团公告为准。
- key: c2
  kind: practice
  statement: LongCat-2.5 的长程 Agent 能力提升来自整条训练链路扩展：长程轨迹数据、真实 Agent 失败轨迹转训练任务、partial rollout 异步 RL、动态过采样过滤全对/全错样本组、跨 checkpoint 梯度和旧轨迹偏差校正，并用环境断网/清除 git 历史/LLM judge 等约束减少钻空子。
  evidence: 正文第 01 节“代码与长程智能体”逐项列出上述训练设计与环境约束。
  confidence: medium
  scope: 长程 Agent 强化学习数据与环境设计
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: 针对显存与带宽受限的国产算力芯片，LongCat-2.5 同时在模型架构、芯片适配与部署策略上做协同优化，以支撑大模型推理落地。
  evidence: 开源公告引言明确“针对显存与带宽受限的国产算力芯片，在模型架构、芯片适配与部署策略上深度协同优化”，并在高效推理/国产算力章节展开。
  confidence: medium
  scope: 国产算力上的大模型部署
  relation: new
  targets: []
  note: 未在摘要给出具体硬件型号与吞吐数值。
claim_effects:
- key: c1
  relation: new
  claim_id: C-004
  targets: []
- key: c2
  relation: new
  claim_id: C-005
  targets: []
- key: c3
  relation: new
  claim_id: C-006
  targets: []
open_questions:
- 开源权重之外，完整训练 recipe、推理成本和独立评测复现仍需验证。
---

## 文章速览

- **研究问题 / 背景**：长程智能体、Visual Coding 和 3D/创意设计需要更强的原生多模态基座，同时要能在国产算力上高效部署。
- **方法与材料**：美团 LongCat-2.5 开源公告，说明许可、模型规模、训练链路、视觉能力、推理优化与开源开放。

## 核心观点与论证

文章把开源定位为“从看见，到抵达”：模型不只回答问题，还要在复杂代码库、完整项目构建、Visual Coding 和专业办公场景中端到端交付。提升不是单点改动，而是训练链路整体扩展：更多长程轨迹、把真实 Agent 失败轨迹转为可复现可验证任务、partial rollout 异步强化学习、按通过率动态调整过采样并过滤全对/全错样本组、对跨 checkpoint 旧轨迹做梯度校正；同时通过断网环境、清除 git 历史/缓存和 LLM judge 监督，约束重复思考/重复工具调用等“钻空子”。模型侧同时优化视觉 token 统一建模与国产算力部署协同。

## 关键结论、数据与事实

- 开源：MIT 协议，支持商用部署与二次训练，无需额外授权。
- 规格：1.6T 总参数、48B 激活/token、100 万 token 上下文。
- 训练约束：partial rollout、动态过采样、跨 checkpoint 梯度校正、环境隔离与 LLM judge。
- 体验：提供端到端测评示例与技术博客链接（厂商侧）。

## 对团队 / 业务的启示

若团队要微调或商用部署，MIT 协议降低了合规门槛，但需要评估实际显存/带宽需求与国产算力适配。更值得借鉴的是把线上真实失败轨迹转成可复现任务、并用环境与 judge 约束防止 reward hacking 的训练思路；不要只关注模型榜单分数。

## 局限、争议与待验证

公告是开源宣传文，缺少独立第三方跑分、完整训练成本、硬件型号和吞吐/延迟明细；开源权重不等于完整训练 recipe 开源。长程任务中的工具权限、安全和环境边界仍需使用方自己补齐。

## 关联阅读

与 [基础大模型与前沿研究](../README.md) 中 LongCat-2.5 发布、EMNLP 论文精选相关；可与美团 Keeta 客服 RSI 的失败轨迹闭环对照。
