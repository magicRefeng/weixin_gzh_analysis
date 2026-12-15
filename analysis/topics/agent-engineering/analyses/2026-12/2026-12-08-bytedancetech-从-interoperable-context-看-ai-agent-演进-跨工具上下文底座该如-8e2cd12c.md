---
schema_version: 1
article_uid: bytedancetech:2026-12-08:8e2cd12c
account: bytedancetech
article_title: 从 Interoperable Context 看 AI Agent 演进：跨工具上下文底座该如何落地？
published_at: '2026-12-08T18:28:00+08:00'
source_url: https://mp.weixin.qq.com/s?__biz=MzI1MzYzMjE0MQ%3D%3D&idx=1&mid=2247525158&sn=34fbd4652701d4389eac7587c9457c47
article_path: accounts/bytedancetech/articles/2026-12/2026-12-08-从-interoperable-context-看-ai-agent-演进-跨工具上下文底座该如-8e2cd12c.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-15T20:10:00+08:00'
ingested_at: '2026-12-15T19:55:39+08:00'
analyzer: workbuddy-manual-init
summary: 跨 Agent 上下文互操作已有协议共识，但落地还需解决规模化分层读取、记忆流转规范和团队权限治理。
key_points:
- 公开信主张通过 MCP、AGENTS.md、Agent Skills、Agent Plugins 等标准跨 Agent 复用上下文。
- 上下文规模增长后必须采用“先目录摘要、再按需读取原文”的分层访问，不能全量塞入上下文窗口。
- 协议标准仍有空白：Agent Plugins 1.0 暂无 hooks；团队协作需要多租户隔离和目录级权限。
claims:
- key: c1
  kind: fact
  statement: 2026 年 12 月 7 日 OpenAI、微软、英伟达和 Notion 联合发布 Interoperable Context 公开信，主张用户与团队上下文应依托 MCP、AGENTS.md、Agent Skills、Agent Plugins 等开放标准跨 Agent 复用。
  evidence: 文中引用公开信的时间、发起方与核心观点，并补充公开信也认为对话历史、记忆、个性化等内部状态可合理保留在 Agent/宿主内部。
  confidence: high
  scope: 行业公开信主张
  relation: new
  targets: []
  note: 公开信为倡议而非强制标准。
- key: c2
  kind: conclusion
  statement: 跨 Agent 上下文落地的首要工程约束是规模：项目文档与历史会话积累到数百份后，全量拼入窗口会推高 Token 消耗、稀释关键信息并降低推理准确率，必须转为分层按需读取。
  evidence: 文中指出全量塞入的具体问题，并说明 OpenViking 采用“先看目录摘要、再按需读取原文”的分层访问机制。
  confidence: high
  scope: 多 Agent 协作中的项目知识、历史会话与经验记录
  relation: new
  targets: []
  note: ''
- key: c3
  kind: conclusion
  statement: 只靠开放协议不足以支撑企业协作：Agent Plugins 1.0 目前未包含 hooks，自动记忆流转存在规范空白；团队场景还需要多租户隔离、个人记忆隔离和目录级权限管理。
  evidence: 文中列出三项现实挑战：规模增长后的分层访问、协议与自动记忆流转的空白、团队协作的隔离与权限治理，并指出公开信同时承认并非所有数据都需互操作。
  confidence: medium
  scope: OpenViking 工程实践与当前 Agent 插件生态
  relation: new
  targets: []
  note: 包含作者所在开源项目的立场。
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
- 公开标准如何在保持安全和权限边界的同时实现自动记忆流转？跨工具上下文的评测基准尚未出现。
---

## 文章速览

- **研究问题 / 背景**：多家公司联合倡议“可互操作的上下文”，但跨 Agent 的真实落地仍受限于上下文规模和协议空白。
- **方法与材料**：文章结合公开信内容、Notion CEO 关于约一半页面由 Agent 创建的观察，以及开源项目 OpenViking 的工程实践展开。

## 核心观点与论证

公开信认为共享知识库、指令、技能、插件和工作文档应跨产品复用，MCP、AGENTS.md、Agent Skills、Agent Plugins 等标准是路径；Obsidian CEO 则强调开放文件格式。作者认为两者都指向“上下文成为多 Agent 时代的基础设施”，但协议连通不等于可用，实际工程还面对三类问题：上下文过多时不能全量塞入窗口；内部记忆是否以及如何流转缺少规范；团队使用需要隔离与权限治理。

## 关键结论、数据与事实

- 公开信时间：2026-12-07；发起方：OpenAI、微软、英伟达、Notion。
- 文中引用 Notion 约一半页面由 AI Agent 创建，作为上下文互操作需求的旁证。
- 工程约束：大规模场景需目录摘要与按原文按需加载；对话历史、记忆、个性化可留在内部；Agent Plugins 1.0 暂未包含 hooks；企业协作需要多租户与目录级权限。

## 对团队 / 业务的启示

若准备多 Agent/多工具协作，先不要假设“接了 MCP 就能共享上下文”。应设计：①可检索的目录摘要层与原文读取层；②哪些状态必须共享、哪些只留本地的边界；③租户与目录级权限；④跨工具导入导出格式。项目知识库可参考“开放文件 + 分层索引”的方式，而非把所有内容拼进系统提示。

## 局限、争议与待验证

文章带有开源产品推广视角，OpenViking 的能力陈述（支持 MCP/Agent Skills/Plugins 1.0，接入多个 Agent）缺少独立评测。公开信本身也承认并非所有上下文都应互操作，因此“全量打通”既不可能也无必要；跨工具权限与合规边界仍需企业自行验证。

## 关联阅读

与 [Agent 工程化与上下文工程](../README.md) 中上下文工程、记忆与工具调用结论相关；可与美团“Ontology 在搜索运营”的企业知识语义化实践互参。
