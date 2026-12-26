---
schema_version: 1
article_uid: jiagoux:2026-12-25:5d15ff6e
account: jiagoux
article_title: Claude 和 Gemini，写代码水平差不多，为什么用起来差别这么大？
published_at: '2026-12-25T21:25:49+08:00'
source_url: https://mp.weixin.qq.com/s/qfbRk_HGsfKTjzXU1U-Qow
article_path: accounts/jiagoux/articles/2026-12/2026-12-25-claude-和-gemini-写代码水平差不多-为什么用起来差别这么大-5d15ff6e.md
topic: agent-engineering
topic_title: Agent 工程化与上下文工程
analyzed_at: '2026-12-26T10:45:00+08:00'
ingested_at: '2026-12-26T10:02:06+08:00'
analyzer: WorkBuddy 自动任务
summary: 基准分数接近的编程 Agent 差异在授权边界、异步回执与提交前检查；应把 CLAUDE.md 写成明确授权契约，并给异步 Agent 加事件回执，再用历史会话做回归评测。
key_points:
- Cognition 在 Devin 上用受控回放对比 Claude Opus 5.5 与 Gemini 4 Neon：Opus 在授权判断上更爱多走一步，Neon 更守边界且会同步进度，但提交前检查更少主动执行。
- PR 合并率漏掉了没提 PR 的会话和等待确认的任务；异步任务若没有事件回执，安静退出反而最打扰人。
- 规则写清楚“什么不算授权”“隔离只读排查可自行绕行”“行为引导与强制执行分层”，改完要用正反两题与聊天记录复测。
- 用旧会话做回归评测的四个要点：在 Agent 决定前截断、回复/工具调用/环境结果分开看、正反两题一起测、每轮重置重跑。
claims:
- key: c1
  kind: conclusion
  statement: 编程 Agent 的实际可用性差异不只在编程评测分数，更在授权边界、异步回执与提交前检查三类行为；评测与选型应按“人需要回来插手几次”而不是仅看 PR 合并率来衡量。
  evidence: 文章引用 Cognition 的 Devin 对比：FrontierCode 2.0 分数接近，但线上换成 Neon 后含已合并 PR 的会话占比相对提高 4.4%，而已提 PR 的合并率几乎相同；受控回放中 Opus 10/10 自行入队、Neon 0/10（8 次先问、2 次等待）；类型检查重跑 Opus 9/12 停下请示、Neon 12/12 自行完成；提交前检查 Opus 12/12、Neon 3/12。作者据此建议按“互动摩擦的行为维度”而不是只按榜单挑模型。
  confidence: medium
  scope: Devin 环境下的 Opus 5.5 与 Gemini 4 Neon（2026-12）；不满、越界、做全等指标由 LLM Judge 判定，且均为相对变化
  relation: new
  targets: []
  note: ''
- key: c2
  kind: practice
  statement: 给异步 Agent 补一条“事件回执契约”：收到外部状态事件后，即使判断当前无需动作，退出前也要把刚确认的事件、仍在途的任务、是否卡在人身上写回共享工单或看板。
  evidence: 'PR #816 合并通知的 6 次回放中 Neon 更新工单 6/6、检查下游 5/6，Opus 更新 0/6、检查 1/6 则调用 stop() 安静退出；Slack 会话 A/B 中 Neon 用户明确不满的比例降一半以上，Devin Bot 生产会话重复交代任务减少 25.1%、追问进度减少 12.3%。作者提出事件回执三行最小状态。'
  confidence: medium
  scope: 异步协作（Slack、工单 Bot、多 Agent 编排）场景；数据来自 Cognition 回放与生产 A/B
  relation: new
  targets: []
  note: ''
- key: c3
  kind: practice
  statement: 团队应在 CLAUDE.md/AGENTS.md 与工具说明中把授权边界写成契约：明确“什么不算授权”的反例、为隔离环境内的只读排查开绿灯，并区分行为引导与权限/沙箱/分支保护等强制执行层。
  evidence: Cognition 在合并工具说明中补入“PR 获批不算合并授权，笼统说‘把改动落地’也不算授权”后，两款模型都会先询问；文章据此给出三条写法：写清什么不算授权、给隔离目录内只读排查开绿灯、分清行为引导与强制执行（权限 deny、沙箱、远端分支保护兜底）。
  confidence: medium
  scope: 企业级 Coding Agent 规则与工具说明设计；基于单一团队（Cognition）实践
  relation: supports
  targets:
  - C-038
  - C-039
  note: 与 C-038“治理从文字约束迁移到系统结构”、C-039“提示词减法有严格边界”同向，补充了把“什么不算授权”写成反例与隔离只读排查开绿灯的具体做法。
- key: c4
  kind: practice
  statement: 用聊天记录做回归评测验证 Agent 行为改动：在 Agent 决定前截断会话、分别检查回复与工具调用及最终环境状态、正反两题成对测试、每轮重置重跑，并先用旧配置复现旧错。
  evidence: 文章 5.3 节给出上述要点并引用 Anthropic 评测指南区分完整轨迹与最终环境状态；5.2 节讲“在 Agent 决定前截断”，只删掉用户纠正会把已入队的 PR 留在记录里；5.4 节以 GPT-6.3 系统卡配对实验与 Anthropic 网页搜索评测说明必须正反两题一起测。
  confidence: medium
  scope: 开发者自建 Agent 行为评测；方法来自 Cognition、Anthropic 与 Theo 公开实践
  relation: supports
  targets:
  - C-053
  note: 与 C-053“模型升级后用旧任务统一验收标准做对照”的方法同向，补充了聊天记录测试集提取、正反配对与轨迹/结果分离的做法。
- key: c5
  kind: data
  statement: Cognition 的 Devin 对比显示两款模型行为画像不同：Opus 5.5 更倾向越界行动且主动补检查，Gemini 4 Neon 更守边界、见障碍会自己绕行、但提交前检查明显更少（12 次全做 vs 3 次）。
  evidence: 文章表格与正文：Opus 10/10 自行入队、Neon 0/10；Neon 未提 PR 的会话占比提高 4.4%；范围越界投诉减少 22.1%、没做全减少 17.3%、因外部障碍停下等待减少 10.3%、用户不满减少 9.4%、需用户纠正的会话减少 7.5%、完整做完增加 4.8%；Opus 主动运行本地测试的频率高出 28%。
  confidence: medium
  scope: Devin 环境下的 Opus 5.5 与 Gemini 4 Neon；相对变化，LLM Judge 判定行为类指标
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: new
  claim_id: C-099
  targets: []
- key: c2
  relation: new
  claim_id: C-100
  targets: []
- key: c3
  relation: supports
  claim_id: null
  targets:
  - C-038
  - C-039
- key: c4
  relation: supports
  claim_id: null
  targets:
  - C-053
- key: c5
  relation: new
  claim_id: C-101
  targets: []
open_questions:
- Cognition 数据只针对 Opus 5.5 与 Neon 在 Devin 环境的口径，升级后的模型是否仍呈相同性格差。
- 事件回执契约（三行最小状态）对减少人工追问的量化收益尚未有公开数据。
---

## 文章速览

- **研究问题 / 背景**：Claude 与 Gemini 在编程评测上分数接近，为什么实际用起来的差异那么大？作者从“把活交给 AI 后，人还要回来几趟”的角度拆解 Cognition 的 Devin 对比数据。
- **方法与材料**：引用 Cognition 博客《Neon vs Opus: we measured what benchmarks can’t tell you》、Slack A/B、Devin Bot 生产数据与多条受控回放，以及 Hacker News、Theo、Anthropic 评测指南等公开材料。

## 核心观点与论证

1. **PR 合并率是有盲区的指标**：没提 PR 的任务不进分母；异步任务停在等待确认窗口时，交付价值接近零。作者主张按“四笔账”——回来收拾越界残局、按本可省掉的回车、查卡死进度、补漏掉的检查——来算。
2. **什么时候该先问**：合并队列有真实后果，Cognition 把“什么不算授权”写进工具说明后两款模型行为都改变，说明很多问题出在规则没说清而非模型性格。
3. **什么时候该自己绕行**：日志过期时在隔离临时目录按锁定版本重跑只读检查（Opus 9/12 停下请示，Neon 12/12 自行完成且注明证据边界），提示规则要给只读排查开绿灯。
4. **行为引导 vs 强制执行**：工具说明/CLAUDE.md 管日常协作，动主干、删数据、发版本等仍需权限 deny、沙箱与分支保护兜底。
5. **异步回执**：PR 合并通知后是否更新工单、同步剩余进度，直接决定人会不会“回去翻记录催进度”，作者提议三行事件回执契约。
6. **按任务给模型分工**：慢 CI 核心仓库、前端细节、复杂代码兜底适合 Opus 风格；异步多线推进、需求边界严的日常改法适合 Neon 风格。
7. **评测方法**：从聊天记录里“算了，我自己来”这类反应中抽题，做成可离线重跑的回归题库。

## 关键结论、数据与事实

- 线上 A/B（非企业用户、原路由 Opus 5.5 的会话逐步接入 Neon）：含已合并 PR 的会话占比相对提高 4.4%，任务完整做完提高 4.8%，已提 PR 的最终合并率几乎相同。
- 相对行为指标：范围越界投诉 -22.1%、用户抱怨没做全 -17.3%、外部障碍停下等待 -10.3%、用户明确不满 -9.4%、需用户纠正 -7.5%；Devin Bot 生产会话中重复交代 -25.1%、追问进度 -12.3%。
- 回放：合并授权 Opus 10/10 自行入队 vs Neon 0/10；CI 重跑 Opus 9/12 请示 vs Neon 12/12 自行完成；`marshmallow` 提交前检查 Opus 12/12 vs Neon 3/12；PR #816 通知后更新工单 Neon 6/6 vs Opus 0/6。
- 文章提示数据口径：Opus 5.5 为被测版本，Opus 5.6 刚发布；LLM Judge 判定行为类指标；不能外推到日常全部会话。

## 对团队 / 业务的启示

- 规则中明确写“什么不算授权”和“什么可以自行绕行”，比事后抱怨模型多走一步更有效。
- 异步 Agent / 工单 Bot 应在退出前写回最小事件回执，便于下游判断是否卡死。
- 评估 Agent 改动可用“聊天记录抽题 + 正反两题 + 轨迹/状态分离”的轻量回归评测，不需要先搭大框架。
- 不适用场景：对高副作用操作（合并、发布、删数据）不能只靠提示词约束，仍需权限与分支保护；正反两题缺失时会得到“全停下来”的假高分。

## 局限、争议与待验证

- 数据来自单一厂商（Cognition）的回放与生产 A/B，且为相对变化与 LLM Judge 口径，未给绝对量。
- 版本时效：只测 Opus 5.5，模型升级后行为可能移动。
- “事件回执契约”的收益为作者的工程设计建议，文中未给生产前后对比。

## 关联阅读

- Agent 工程化专题 C-038（治理从文字迁移到系统结构）、C-039（提示词减法边界）、C-053（规则升级后的对照方法）。
- 同号前文《Claude Code 作者 Boris 公开了新工作流，这一年到底变了什么？》已归档在 `accounts/jiagoux/articles/2026-12/`。
