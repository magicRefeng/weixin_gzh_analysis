---
schema_version: 1
article_uid: jiagoux:2026-10-06:256e73e9
account: jiagoux
article_title: Codex Harness 源码拆解：Agent 控制面如何嵌进业务系统
published_at: '2026-10-06T23:29:32+08:00'
source_url: https://www.yeyulingfeng.com/a/1131963.html
source_kind: mirror
article_path: accounts/jiagoux/articles/2026-10/2026-10-06-codex-harness-源码拆解-agent-控制面如何嵌进业务系统-256e73e9.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-15T20:50:00+08:00'
ingested_at: '2026-12-15T20:32:45+08:00'
analyzer: workbuddy-manual-init
summary: Codex Harness 把模型输出变成可继续、可观察、可审批、可恢复的工作过程：Model 提议、Harness 管运行现场、Host 放进产品，且业务状态与运行状态必须分离。
key_points:
- Model/Harness/Host 三层分工：Harness 负责上下文、工具路由、审批、沙箱、事件与恢复。
- Thread/Turn/Step/Item 构成时间线；StepContext 在单次采样冻结上下文、工具计划和权限视图。
- 业务系统拥有订单、权限、事务与幂等事实；turn/completed 不代表业务事务提交。
claims:
- key: c1
  kind: conclusion
  statement: Codex Harness 的核心不是“再调一次模型”，而是把模型输出放进受控工作流程：Model 在当前上下文提议下一步，Harness 负责上下文、工具路由、审批、沙箱、事件和恢复，Host 把整个过程放进 CLI/IDE/业务面板。
  evidence: 正文“三层关系”明确给出 Model 提议、Harness 让动作在边界内发生、Host 把过程放进产品的分工，并用物流运营改路线场景说明业务事实仍属业务后端。
  confidence: high
  scope: Codex Harness 平台架构
  relation: new
  targets: []
  note: 文章基于特定版本源码分析，作者提示版本变动快。
- key: c2
  kind: practice
  statement: Codex 用 Thread、Turn、Step、Item 表达不同时间尺度，并以 StepContext 在一次模型采样时冻结上下文、工具计划、环境与权限视图，使模型看到的工具说明和运行时实际分派来自同一份计划；run_turn 还需汇合输入队列、打断、自动压缩、工具结果与取消。
  evidence: 正文指出 StepContext 为 request-scoped，捕获一次采样请求的上下文/工具/MCP/权限预算，ToolRouter 定义最终工具计划；run_turn 小节列出输入队列、preempt、auto-compact、取消等汇合逻辑。
  confidence: medium
  scope: Codex Harness 源码样本（2026-10 基线）
  relation: new
  targets: []
  note: 文中注明源码变动快，按行号引用会过期。
- key: c3
  kind: conclusion
  statement: 业务状态与运行状态必须分开：Thread/Turn/Item 保存运行过程，订单、退款、发布等事实仍归业务后端；turn/completed 只表示本轮 Agent 工作结束，不代表业务事务提交，工具 schema 也不能替代后端权限、幂等、审计与回滚。
  evidence: 正文“业务状态和运行状态分开看”明确以订单、退款、发布为例，强调 Harness 保存过程证据、业务系统保存权威事实，两者关联但不能混成一层。
  confidence: high
  scope: Agent 接入业务系统
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-027
  targets: []
- key: c2
  relation: new
  claim_id: C-028
  targets: []
- key: c3
  relation: new
  claim_id: C-029
  targets: []
open_questions:
- Codex app-server 仍标示实验性，协议与实现变动快；源码行号/对象名会随版本过期；最少权限与审批仍需接入业务权限系统。
---

## 文章速览

- **研究问题 / 背景**：Agent 进入业务系统后，一次模型输出如何变成能继续、观察、审批和恢复的工作过程。
- **方法与材料**：对 Codex Harness 特定版本源码的架构拆解，涉及 Model/Harness/Host、Thread/Turn/Step/Item、run_turn、app-server 和业务系统边界。

## 核心观点与论证

作者先用 Model/Harness/Host 分层：模型提出下一步，Harness 把动作放进运行时边界内执行，Host 是承载产品。进入业务场景后，问题变成过程管理：用户中途补约束、工具已经在跑、需要人工审批、前端断开还要继续，最终还要能复盘 Agent 看过什么、调过什么、哪一步被批准。Codex 用 Thread（可恢复长期会话）、Turn（一次请求及后续工作）、Step（一次模型采样上下文）、Item（消息/命令/工具调用/审批/结果）组织时间线；StepContext 在单次采样冻结请求视图，避免模型按旧工具/权限调用而运行时已变化。run_turn 统一汇合输入队列、preempt 打断、工具结果、auto-compact 与取消。

## 关键结论、数据与事实

- Harness 职责：上下文装配、工具路由、沙箱、审批、事件流、压缩、恢复。
- 时间线对象：Thread/Turn/Step/Item；StepContext 的“capture once”一致性边界。
- 业务边界：订单、退款、发布、权限、幂等和事务在业务后端；turn/completed 不等于业务提交；审批运行动作也不等于拥有业务授权。
- 三种入口：exec 面向一次性任务，SDK 面向服务端编排，app-server 面向产品内长生命周期/可中断任务；app-server 仍为 experimental。

## 对团队 / 业务的启示

构建企业 Agent 平台时，不要把所有状态塞进聊天记录：至少区分任务/轮次/步骤/事件对象，并为每次模型采样固定上下文与工具视图。业务写入应通过后端幂等键、权限和审批，运行时可观测但不能替代业务事实。接入 Codex app-server 时注意实验性、权限等级和业务系统边界。

## 局限、争议与待验证

文章是源码解读，针对特定 main 提交；官方接口和对象可能演进。作者也提醒 OpenAI 的评测/试点数字不可直接外推，app-server 等仍有实验性说明。实际企业接入还需验证沙箱/网络隔离、凭据不落模型环境和跨系统事务补偿。

## 关联阅读

与 [Agent 工程化与上下文工程](../README.md) 中状态与恢复、工具治理结论相关；来源为架构师公众号的夜雨聆风镜像页，归档标注 `source_kind=mirror`。
