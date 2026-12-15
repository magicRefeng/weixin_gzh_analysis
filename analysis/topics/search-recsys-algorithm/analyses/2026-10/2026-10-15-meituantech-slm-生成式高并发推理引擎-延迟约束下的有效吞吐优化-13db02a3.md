---
schema_version: 1
article_uid: meituantech:2026-10-15:13db02a3
account: meituantech
article_title: SLM 生成式高并发推理引擎：延迟约束下的有效吞吐优化
published_at: '2026-10-15T10:00:00+08:00'
source_url: https://tech.meituan.com/2026/10/15/Small-Language-Model-in-meituan.html
source_kind: official
article_path: accounts/meituantech/articles/2026-10/2026-10-15-slm-生成式高并发推理引擎-延迟约束下的有效吞吐优化-13db02a3.md
topic: search-recsys-algorithm
topic_title: 搜索推荐算法与大模型
analyzed_at: '2026-12-15T20:40:00+08:00'
ingested_at: '2026-12-15T20:30:59+08:00'
analyzer: workbuddy-manual-init
summary: 搜推在线 SLM 请求具有确定 decode/beam 上界，可用静态 DAG 编译执行；美团方案把平均端到端延迟压到 20ms 内，Prefill-only 有效 MFU 67%、吞吐约为 SGLang 10 倍。
key_points:
- 在线搜推 SLM 负载可归约为有界生成：Prefill-Only 或固定 decode 次数的 Beam Search。
- 将完整业务请求编译成静态 DAG，结合 AOTInductor、Packed Prefill、请求内 K/V 共享和选择性 FP8。
- 报告三类负载平均端到端<20ms、P99约70ms；Prefill-only 有效 MFU 67%，吞吐约 SGLang 10 倍。
claims:
- key: c1
  kind: conclusion
  statement: 搜推在线 SLM 的工作负载属于“有界生成”：输入规模、decode 次数和 beam 宽度可预先界定；因此可围绕整个业务请求做静态 DAG 编译与执行边界约束，而不必照搬开放式文本生成的通用推理引擎。
  evidence: 摘要定义 Prefill-Only（decode 次数 0）与固定 beam width/decode 次数两类请求，并说明其控制流、状态容量和执行资源可在部署前界定。
  confidence: high
  scope: 搜索推荐在线小模型推理场景
  relation: new
  targets: []
  note: ''
- key: c2
  kind: data
  statement: 美团 SLM 推理引擎在平均端到端时延低于 20ms 约束下，Prefill-only 有效 MFU 达到 67%，吞吐较 SGLang 约提升 10 倍；三类负载平均端到端<20ms、P99约70ms。
  evidence: 摘要与正文给出三类负载平均端到端延迟均低于 20ms、P99 约 70ms、Prefill-Only 混合精度 MFU 67%、约为 SGLang 10 倍；短 prompt Beam Search MFU 41%、约 6 倍。
  confidence: medium
  scope: 美团搜索推荐 SLM 推理引擎基准
  relation: new
  targets: []
  note: 平台自报基准，硬件、batch、SGLang 版本等细节需核对原文；不直接等于业务收益。
- key: c3
  kind: practice
  statement: 其性能来自按负载特征重做执行路径：静态 DAG 编排完整业务请求、AOTInductor 离线编译、Packed Prefill、请求内共享前缀 K/V 布局、固定 Beam Search 编译与选择性 FP8 矩阵计算。
  evidence: 引言和目录列出上述优化项，并说明输入变长打包、请求内 K/V 布局和编译路径等均针对有界生成工作负载设计。
  confidence: medium
  scope: 低延迟在线搜推推理系统工程
  relation: new
  targets: []
  note: ''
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
- 基准测试硬件、SGLang 版本与同等延迟约束下的公平性需复核；业务全面替换收益仍看线上 AB。
---

## 文章速览

- **研究问题 / 背景**：搜推场景希望用 0.5~1B 的 SLM 做相关性判断、意图理解和生成式推荐，但在线端到端时延要求极低，通用 LLM 推理引擎并非为此设计。
- **方法与材料**：从“具有确定 decode 上界的请求”出发，重构执行路径，并给出多类负载与通用推理引擎的对比数据。

## 核心观点与论证

文章先把搜推在线请求拆成两类：Prefill-Only（只跑一次 prefill，取最后有效 token 的 logits 或 embedding 做分类）与 Beam Search（一次 prefill + 固定 decode 次数）。这类请求的输入、状态和最大迭代次数可预先界定，所以系统可以把完整业务请求组织成静态 DAG，在节点内做编译和布局优化，而不是运行时动态调度每个生成 token。具体优化包括 AOTInductor 编译、Packed Prefill 处理变长样本、请求内共享前缀的 K/V 布局、固定 Beam Search 单节点编译和选择性 FP8 矩阵计算。

## 关键结论、数据与事实

- 性能：三类负载平均端到端时延 <20ms、P99 ≈70ms。
- 吞吐：Prefill-only 有效 MFU 67%，约 SGLang 10 倍；短 prompt Beam Search 有效 MFU 41%，约 6 倍。
- 典型 QPS：约 0.6B Prefill-only（每请求 15 条样本）约 100 request QPS（约 1,500 sample/s）；0.5B 短/长 prompt Beam Search 约 300/120 request QPS。

## 对团队 / 业务的启示

如果在线模型调用的是有固定 decode 上限的分类/排序/召回模型，可先把整条请求建模为静态计算图，再按节点做编译、打包和布局优化；不要直接用通用生成式引擎的调度路径。先把端到端 P99 和有效 MFU 同时作为优化目标，避免只压单点算子却引入调度开销。

## 局限、争议与待验证

文章是自研引擎与 SGLang 的特定基准对比，缺少同等硬件、版本、并发与批处理配置的系统消融；模型精度变化和线上业务效果也需单独验证。该方案依赖“有界生成”前提，不适用于开放式长文本 Agent。

## 关联阅读

与 [搜索推荐算法与大模型](../README.md) 中 MTFM 基座模型相关；可与长上下文推理/基础模型专题交叉参考。
