---
schema_version: 1
article_uid: dolphin07:2026-07-19:78115adb
account: dolphin07
article_title: 手把手做一个 Cursor Agent Window 插件：把个人 SDD AI 工作流变成团队默认能力
published_at: '2026-07-19T10:15:17+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=Mzg3NjgyODE2MQ%3D%3D&idx=1&mid=2247484294&sn=72fa165672bbdae094032156f6593a5f
article_path: accounts/dolphin07/articles/2026-07/2026-07-19-手把手做一个-cursor-agent-window-插件-把个人-sdd-ai-工作流变成团队-78115adb.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-16T00:20:00+08:00'
ingested_at: '2026-12-16T00:07:55+08:00'
analyzer: workbuddy-manual-init
summary: 个人提效靠 Prompt/Skill，团队下限靠环境：Cursor Agent Window 插件用 Rules/Commands/Skills/Subagents/Hooks/MCP 六类组件锁不确定性，以完成门禁和单一事实源收敛团队行为。
key_points:
- 团队交付质量由最差一次行为决定，知识复制不改变行为，需用插件承载默认环境与硬边界。
- 六类组件各锁一种不确定性：Rules 自动介入、Commands 固定入口、Skills 方法知识、Subagents 独立评审、Hooks 生命周期边界、MCP 读写真实状态。
- 完成门禁把“声称完成”拆成跑真实验证写证据 + 检查证据存在/pass/未过期；插件可厚但事实源只能有一个，度量看证据与返工而非安装量。
claims:
- key: c1
  kind: conclusion
  statement: 个人 AI 提效抬高能力上限，团队交付由行为下限决定；团队想稳定提效，应把默认流程与硬边界放进 Agent 的工作环境（如 Cursor Agent Window 插件）而非只分发 Prompt/Skill；插件六类组件分别锁定不同不确定性：Rules 自动介入、Commands 稳定入口、Skills 复用方法、Subagents 独立评审、Hooks 确定性命中边界、MCP 读写真实工具与状态。
  evidence: 文章开头指出同一需求交给十人，质量由最差一次决定；并给出六类组件对应表（触发方式与锁住的不确定性），指出插件改变的是 Agent 工作环境而非编辑器界面。
  confidence: medium
  scope: Cursor Agent Window 团队化工作流
  relation: new
  targets: []
  note: 基于 2026 年 7 月 Cursor 插件定义，平台能力可能变化。
- key: c2
  kind: practice
  statement: 完成门禁应把“完成”从一句自然语言拆成可验证动作：先运行仓库定义的真实验证并把结果写入证据目录，再由 completion gate 检查最新证据是否存在、是否 pass、是否过期、当前阶段是否允许收工；可按团队成熟度采用 advisory（仅警告）、audit-only（需写明 override 原因并留痕）、enforced（直接阻断）三档。
  evidence: 文章第六节给出 hooks beforeSubmit 调用 gate-hook，MCP 动作 lattice_run_pipeline 与 lattice_completion_gate，及三档策略表；同时说明验证只覆盖已定义检查，不保证软件绝对正确。
  confidence: medium
  scope: Coding Agent 完成门禁与验证
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: 团队控制面必须保持单一事实源：流程阶段与门禁由 runtime 计算，Command、Canvas、CI 只读同一事实源；否则插件会与 runtime/CI 各算一套而冲突。衡量效果应看行为证据（多少任务有完整 Spec/Plan、Review/验证记录、首次验证通过率、门禁绕过次数、返工与交付周期），而不是安装量。
  evidence: 文章第七节强调“插件可以厚，事实源只能有一个”，第八/九节给出安装验证与度量建议：每个任务关联 Work Item 把 Spec/Plan/验证/结果挂在一起，入口负责带证据、runtime 产生记录、度量交给独立视图。
  confidence: medium
  scope: 团队 AI 工程控制面治理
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
- advisory/audit-only/enforced 三档如何选择与迁移？门禁绕过率、首次验证通过率与交付周期下降的实测数据未给出。
---

## 文章速览

- **研究问题 / 背景**：个人用 AI 提效依赖好 Prompt/Skill，但把这些发给团队通常无效——如何把个人工作流变成团队默认能力？
- **方法与材料**：作者以自己开发的 Cursor Agent Window 插件 Lattice Studio 为例，拆解六类组件、最小骨架、MCP server、完成门禁与安装验证。

## 核心观点与论证

作者先区分能力上限与行为下限：知识可以复制，行为只能靠环境收敛。团队里有人先写 Spec、有人直接改代码，最终交付质量由最差一次决定。Cursor 插件不是界面扩展，而是 Agent 的工作环境：Rules 在特定文件命中时自动介入流程，Commands 把复杂阶段收敛为业务动词，Skills 提供按需方法，Subagents 提供独立评审，Hooks 在生命周期上做硬拦截，MCP Server 连接真实 runtime 并返回结构化状态。作者特别强调“建议”与“硬边界”的差别：Rule 说完成前要验证仍可能被绕过，因此把完成拆成跑真实验证写证据 + completion gate 检查证据。

## 关键结论、数据与事实

- 六类组件与不确定性一一对应；插件目录含 plugin.json、rules、commands、skills、agents、hooks、mcp.json。
- 完成门禁检查：最新证据存在、pass、未过期、阶段允许；三档策略 advisory/audit-only/enforced。
- 单一事实源：Plugin 不自算阶段和门禁；度量看 Spec/Plan 完整率、Review/验证记录、首次通过率、门禁绕过次数、返工与周期，不看安装量。

## 对团队 / 业务的启示

把团队流程固化为工具环境时，先找出真正需要确定性的边界（权限、完成条件、证据格式），用 Hook/MCP/门禁强制执行；知识和方法用 Rule/Skill 按需加载，避免一次性塞进系统提示。谨慎设计事实源，防止插件、CI、Canvas 各维护一套状态；效果度量应绑定交付证据而非工具装机量。

## 局限、争议与待验证

文章是作者自研插件教程与经验，未提供多团队对照或量化提效数据；“团队下限”判断合理但缺少统计。Cursor 插件、Hooks、MCP 仍处快速演进期，文中 API 细节可能过期；advisory 到 enforced 的迁移条件仅给原则，缺少组织阻力与误伤处理细节。

## 关联阅读

属于 [AI Coding 工程化与度量](../README.md)；与《SDD 实战下篇》的 repo-local contracts、LoopForge 的硬校验与人工验收、Codex Harness 的工具路由/事件流互参。
