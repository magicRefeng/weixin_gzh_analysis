---
schema_version: 1
article_uid: tencenttech:2026-12-24:32e1e870
account: tencenttech
article_title: 从0到1手搓一个 Agent Harness
published_at: '2026-12-24T17:31:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=MjM5ODYwMjI2MA%3D%3D&idx=1&mid=2649812348&sn=777283e18e45bce159d330ea0e69e891
article_path: accounts/tencenttech/articles/2026-12/2026-12-24-从0到1手搓一个-agent-harness-32e1e870.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-25T11:30:00+08:00'
ingested_at: '2026-12-25T10:20:22+08:00'
analyzer: workbuddy-daily-auto
summary: 参考 dsh 用最小实现从一次 HTTP 请求逐层搭出 Agent Harness，用核心代码讲清 agent loop、工具调用、持久化、MCP 与压缩。
key_points:
- 把模糊的 Agent 概念逐层拆成可实现步骤：最小对话→多轮上下文→工具调用→agent loop→session 持久化→工具系统→对外协议→上下文压缩→MCP→subagent，每节只讲核心原理与核心代码。
- 协议层小细节易踩坑：content-type 要显式给出否则可能按表单解析返回 400，Authorization 的 Bearer 后必须有空格；流式需要 stream:true 且 stream_options.include_usage:true 才能拿到用量。
- 工具调用、会话持久化与上下文压缩是一组耦合问题：tool_calls 与 tool 消息必须成对，中途退出、恢复会话、压缩三个位置都要处理，漏一处就会报 400；工具出错应转成字符串结果回传而非抛出。
- 实现刻意只覆盖核心原理，长期记忆、评测、权限分级等未做；作者认为写一遍后能大致理解 CodeBuddy 这类工具各功能背后的实现。
claims:
- key: c1
  kind: conclusion
  statement: 从一次 LLM HTTP 请求出发按功能逐层搭建，是理解 Agent Harness 的有效路径：最小对话、上下文、工具调用、agent loop、持久化、协议、压缩、MCP 与 subagent 各自对应可定位的实现层，而不是含糊的概念。
  evidence: 文章开篇列出的搭建顺序：最小对话→多轮上下文→工具调用→agent loop→session 持久化→工具系统→对外协议→上下文压缩→MCP→subagent；并给出从 OpenAPI 兼容的 chat/completions 一个 fetch 请求开始、逐步扩展的代码演示。
  confidence: medium
  scope: 作者以 dsh 为参考手写的最小实现；用于学习理解而非生产级实现
  relation: supports
  targets:
  - C-031
  note: 以最小可运行代码佐证“Agent Runtime 核心不是模型调用而是任务生命周期与状态管理”。
- key: c2
  kind: practice
  statement: 解析模型响应与工具调用时要处理协议细节：显式设置 content-type 与 Authorization 的 Bearer 空格，流式请求开启 stream 与 include_usage 才能获得 token 用量；tool_calls 与 tool 消息必须成对出现，中途退出、恢复会话与上下文压缩三处都要处理。
  evidence: 文章给出代码与踩坑：content-type 缺失可能被服务端按表单解析直接 400，Bearer 后少了空格则 401；stream_options.include_usage:true 不加则流最后一片无 usage，影响 token 统计与上下文压缩；并指出 tool_calls 与 tool 消息必须成对，三处处理少一处就是 400。
  confidence: medium
  scope: OpenAI 兼容协议下的最小实现经验（作者自述）
  relation: new
  targets: []
  note: 协议与消息配对的具体工程细节。
- key: c3
  kind: practice
  statement: 工具出错不应向上抛出，而应转成字符串结果回传给模型由其下一轮自纠；要求模型做总结时应明确禁止其顺手调用工具，否则可能干扰流程；思考过程无需回填进历史，只保留最终答案。
  evidence: 文章结尾的“印象最深的几个点”直接列出：工具出错别往上抛，变成字符串还给模型，它下一轮自己会改；让模型做总结要明确说不许调工具，不然它真会顺手调；思考过程不用回填到历史里，只要最终答案。
  confidence: medium
  scope: 作者最小实现的实践心得；具体模型行为可能不同
  relation: new
  targets: []
  note: 属于实践层经验，适用边界为原型/学习实现。
claim_effects:
- key: c1
  relation: supports
  claim_id: null
  targets:
  - C-031
- key: c2
  relation: new
  claim_id: C-095
  targets: []
- key: c3
  relation: new
  claim_id: C-096
  targets: []
open_questions:
- 最小实现未覆盖长期记忆、评测、权限分级与多租户隔离，生产可用性待补充。
- 文中对上下文压缩与 subagent 的行为描述为最小实现口径，与工业级 Harness 的差异未量化。
---

## 文章速览

- **研究问题 / 背景**：agent loop、tool call、MCP、subagent、上下文压缩等词很常见，但作者并不清楚它们底层怎样实现，于是参考 dsh 从零写了一个最小 Agent。
- **方法与材料**：按功能逐层构建的可运行最小实现，每节只讲核心原理与核心代码；覆盖面从最小对话一直到 MCP 与 subagent。

## 核心观点与论证

文章的主线是“先能跑，再逐层加能力”：每个功能都尽量只保留核心部分、边界处理能省则省，以便读者把概念和代码对齐。作者在每节给出关键代码与踩坑点（协议格式、流式、中断、工具消息配对、持久化、压缩等）。

## 关键结论、数据与事实

- **协议细节**：content-type 需显式给出（否则可能按表单解析直接 400）；Bearer 后必须有空格（否则 401）；流式要 `stream: true` 且 `stream_options.include_usage: true`，否则拿不到 usage。
- **中断输入**：用 AbortController 配合 `process.once('SIGINT')`，第一次 Ctrl-C 取消请求、第二次走 Node 默认退出。
- **消息配对**：tool_calls 与 tool 消息必须成对，中途退出、恢复会话、上下文压缩三处都要处理。
- **行为建议**：工具出错转字符串回传让模型自纠；总结时明确禁止调用工具；思考过程不回填历史。
- **边界**：长期记忆、评测、权限分级均未做；作者称写完后再看 CodeBuddy 这类工具能大致猜到各功能背后的实现。

## 对团队 / 业务的启示

- **用最小实现校准理解**：把 Harness 拆成可单独运行的小能力层去实现，能暴露协议、消息配对、消息历史等“想当然”的坑。
- **基础设施边界要早想清**：工具错误处理、流式用量、上下文压缩与工具调用成对性，在早期设计里就应视为耦合问题。
- **适合作为培训/入门材料**：可用于团队新人理解 Agent 运行机制；生产级方案仍需补齐权限、隔离、评测与记忆等。

## 局限、争议与待验证

- 文章为学习型原型实现，明确省略了长期记忆、评测与权限分级；其结论不直接代表生产级 Harness 的工程复杂度。
- 各项“踩坑”经验来自作者自述，未给出系统化对照实验。

## 关联阅读

- [Agent 工程化与上下文工程专题](../../README.md) 中 C-027（Harness 负责上下文、工具路由、审批、沙箱、事件与恢复）、C-028（Thread/Turn/Step/Item 与 StepContext）、C-031（Agent Runtime 核心是任务生命周期管理）。
- 同期 jiagoux 的《Claude Code 作者 Boris 公开了新工作流》可对照“给目标与约束 vs 写死步骤”的取舍。
