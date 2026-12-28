---
schema_version: 1
article_uid: beautyarch:2026-12-28:c62517a5
account: beautyarch
article_title: Claude Code 之父 Boris 最新谈 CC 最佳实践
published_at: '2026-12-28T08:00:00+08:00'
source_url: https://mp.weixin.qq.com/s/CuvgtQ2Stx5ZJwWiwa-PmQ
article_path: accounts/beautyarch/articles/2026-12/2026-12-28-claude-code-之父-boris-最新谈-cc-最佳实践-c62517a5.md
topic: ai-coding
topic_title: AI Coding 工程化与度量
analyzed_at: '2026-12-28T11:05:00+08:00'
ingested_at: '2026-12-28T10:22:02+08:00'
analyzer: workbuddy-daily-auto
summary: 本文逐条转述 Boris 的 12 条 Claude Code 实践：把步骤改为目标与约束，用 Projects/云端/verify Skill/Routines 让 Agent 自主验证和持续执行。
key_points:
- 12 条实践与架构师 12-24 文章引用的 Boris 同一组内容高度重合，本文为中文逐条转述并附原帖链接，核心结论按重复来源并入 C-094。
- 作者称在 Anthropic 大部分代码评审、PR 跟进维护和审批由 Claude 完成，认为 AI 评审更细致并提升可靠性，为 C-004 补充厂商内部实践样本。
- 把 PRODUCT.md、DESIGN.md、SECURITY.md 放进代码库，尤其威胁模型能避免 Claude 按最坏情况假设而过度保守，是给 Agent 补充不可推断约束的实例。
- verify Skill、模拟器/Chrome 扩展/Docker 等端到端验证能力，以及每周例行维护的 Routines，是文中两项可复用的具体做法。
claims:
- key: c1
  kind: conclusion
  statement: 高效使用 Coding Agent 的重点正从逐步骤指定做法转向给出目标与约束、让 Agent 按既定节奏自主执行；本文对 Boris 12 条实践的转述与 C-094 源自同一组内容，无新增证据。
  evidence: 文章逐条转述 Claude Code 作者 Boris 的 12 条做法：用高层级提示词替代逐步指令（如“修复所有不稳定测试的根因、用 CI 数据找出、每周一次”而非逐条检查清单），用 Projects、云端会话、auto mode、Routines、verify Skill 让 Agent 长时间自主推进，并把任务目标放大一个量级；文末原文链接为 Boris 的 X 帖（status/2135821781680509089）。
  confidence: medium
  scope: 以 Claude Code 作者 Boris 的公开实践为样本；不限定团队规模
  relation: duplicate
  targets:
  - C-094
  note: 重复来源：与架构师 2026-12-24 文章引用同一组 Boris 12 条实践，本文为中文逐条转述，未提供新的数据或样本。
- key: c2
  kind: fact
  statement: Anthropic 内部大部分代码评审、PR 跟进维护与 PR 审批由 Claude 完成，作者认为 AI 评审更细致并提升了可靠性与质量。
  evidence: 文章第 9 条称，在 Anthropic 大部分代码评审、PR 跟进维护（修复测试与构建、处理评审意见使 PR 可合入）和审批都由 Claude 完成，并称其减轻人工评审负担、提升可靠性与质量；可在会话内用 /code-review medium 等档位或放入 CI 运行。文中未给出缺陷率、返工率等量化指标。
  confidence: low
  scope: Anthropic 内部实践（作者转述 Boris 说法），2026-12；无量化数据
  relation: supports
  targets:
  - C-004
  note: 为“瓶颈从代码生成转为持续管理评审、合入与维护”补充了厂商内部把评审与 PR 跟进自动化的样本，但只有转述、无度量数据，置信度低。
- key: c3
  kind: practice
  statement: 把产品原则、设计原则与威胁模型写入仓库的 PRODUCT.md、DESIGN.md、SECURITY.md，可作为 Agent 的稳定上下文，其中威胁模型能避免模型按最坏情况假设而过度保守。
  evidence: 文章第 8 条称作者开始把构建产品遵循的原则放进 docs/PRODUCT.md、docs/DESIGN.md、docs/SECURITY.md，让团队与 Claude 共享同一套原则；并指出没有威胁模型时 Claude 可能按最坏情况假设、表现过于保守，写清真正关心的安全问题后决策会好得多。
  confidence: medium
  scope: 使用 Claude Code 等 Coding Agent 的工程团队
  relation: supports
  targets:
  - C-025
  note: 为“Context 只放 AI 推不出来的约束、知识条目要短硬可审计”补充了产品/设计/安全原则与威胁模型进仓库的具体载体。
- key: c4
  kind: practice
  statement: 为 Agent 提供可执行的端到端自验证手段（verify Skill、iOS 模拟器、Chrome 扩展、Docker 容器），能显著提升其发现 bug、测试边界情况与修复视觉不一致的能力。
  evidence: 文章第 4 条把“让 Claude 有办法检查自己的工作”称为一年前建议中至今仍最重要的一条，列举 Claude 桌面应用内置 iOS 模拟器、Claude Chrome 扩展点击网站、启动运行服务的 Docker 容器等方式，并建议创建 verify Skill 放入 .claude/skills/ 目录，代码库可放多个并相互嵌套。
  confidence: medium
  scope: 具备可运行测试环境或模拟器的 Coding Agent 工作流
  relation: new
  targets: []
  note: ''
- key: c5
  kind: practice
  statement: 用 Routines 把重复性维护任务设为每周定时执行（清理死代码、模糊测试、固化实验、修不稳定测试、提升 CI 速度、减小构建产物、更新文档），启动时只需直接告诉 Claude，不必打磨完美提示词。
  evidence: 文章第 5 条列出作者每周用 Routines 处理的维护任务清单，并称启动 Routine 只需直接告诉 Claude 或 Tag，不需要花很长时间打磨所谓完美提示词，Claude 能明白意思；第 6 条同时给出好提示词的示例“修复所有不稳定测试的根因。利用 CI 数据找出这些测试。务必全面排查。每周执行一次。”
  confidence: medium
  scope: 使用 Claude Code Routines 的团队；任务需可重复执行并能验证结果
  relation: new
  targets: []
  note: ''
claim_effects:
- key: c1
  relation: duplicate
  claim_id: null
  targets:
  - C-094
- key: c2
  relation: supports
  claim_id: null
  targets:
  - C-004
- key: c3
  relation: supports
  claim_id: null
  targets:
  - C-025
- key: c4
  relation: new
  claim_id: C-101
  targets: []
- key: c5
  relation: new
  claim_id: C-102
  targets: []
open_questions:
- 文章开篇以第一人称称“我在 2024 年创建了 Claude Code”，但文末原文链接指向 Boris 的帖子，存在转述角色混淆，引用时需以原帖为准。
- Claude 承担大部分代码评审是否提升质量与可靠性，文中只有作者主观判断，没有缺陷率、返工率或评审时长数据。
- verify Skill 属于生成者自验，如何在实践中与独立审查/CI 门禁分工，文中未展开。
---

## 文章速览

- **研究问题 / 背景**：Claude Code 作者 Boris 在 X 上重新总结了自己如今使用 Claude Code 的方式（12 条），距离上一次分享已过去很久，模型与产品能力、个人工作方式都发生了变化；本文是玄姐公众号对此的中文逐条转述。
- **方法与材料**：文章按 12 条编号展开，涵盖 Projects/Tag、云端运行、auto mode、verify Skill、Routines、高层级提示词、MCP、PRODUCT/DESIGN/SECURITY 文档、自动代码评审与 PR 审批、性能优化、Artifacts/讲解视频、把任务放大一个量级；文末附原文链接 `x.com/bcherny/status/2135821781680509089`，并夹带 AITutor 与个人微信二维码推广（该号历史文章常见页脚，本文按技术内容处理）。

## 核心观点与论证

文章的主线是：模型变强后，人的角色从“把步骤拆细、盯着执行”转为“给目标、给约束、给上下文，让 Agent 自主规划并持续验证”。第 1—3 条把工作入口从本地终端迁到云端 Projects 与 auto mode，减少等待与人肉审批；第 4 条把“可验证性”作为核心工程投入，让 Agent 能运行端到端测试、看截图、修视觉问题；第 5—6 条用 Routines 与高层级提示词把重复任务交给按周执行的 Agent，而非逐步骤指令；第 7—8 条强调把工具（MCP）与产品/设计/安全原则沉进 Agent 可见的上下文；第 9—12 条则把评审、PR 跟进、性能优化、代码理解与更大任务也交给 Claude，人保留方向与关键架构决策。

需要注意：文章开头第一人称称“我在 2024 年创建了 Claude Code”，而原文链接指向 Boris 的帖子，属于转述视角混淆；分析时应把 12 条归因于 Boris 的原帖，本文作为中文转述。

## 关键结论、数据与事实

- **工作入口**：作者称约 95% 的工作在 Projects 完成、5% 在 Slack 的 Tag 完成；约 6 个月前把工作全部切到云端，可无人值守运行数小时至数周；auto mode 免费且所有套餐默认包含，若拦截了允许的命令可用 `/permissions` 放行。
- **验证与自动化**：建议用 verify Skill 把端到端验证步骤写入 `.claude/skills/`；Routines 每周处理死代码清理、模糊测试、实验固化、修 flaky 测试、CI 提速、减小构建产物、更新文档等维护任务。
- **上下文与评审**：作者配置 GitHub、Datadog、Slack、BigQuery、Google Docs 等 MCP 让 Claude 看到与自己相同的上下文；把产品/设计/安全原则写入 `docs/PRODUCT.md`、`docs/DESIGN.md`、`docs/SECURITY.md`；文中称 Anthropic 大部分代码评审、PR 跟进与审批由 Claude 完成，并称其评审比人更细致（无量化数据）。
- **提示词对比**：反例要求逐个检查 `tests/unit/`、每个跑 5 遍、写 results.txt、再起 Agent 复核、交人确认；正例是“修复所有不稳定测试的根因。利用 CI 数据找出这些测试。务必全面排查。每周执行一次。”
- **推广信息**：文中两处 AITutor 学习平台推广、文末“加我微信”二维码与“阅读原文立即体验 AITutor”属于该号常见页脚；综合账号历史文章与本文技术主体，不判定为广告。

## 对团队 / 业务的启示

- **把高层级目标写成稳定任务模板**：如“每周从 CI 数据找 flaky 并修根因”，比逐条步骤更能利用强模型，也更容易配合 Routines 形成持续维护闭环。
- **为 Agent 补验证环境而不是只补提示词**：verify Skill、模拟器、浏览器扩展、容器化服务，使 Agent 的自验覆盖功能与视觉；但仍需保留独立评审与 CI 门禁，避免把自验当成最终验收。
- **把团队原则写成仓库文档**：PRODUCT/DESIGN/SECURITY 与威胁模型能让 Agent 按团队方式决策，减少“按自己想象的产品做事”和安全上过度保守；文档需要 owner 与定期更新，否则会变成过期规则。
- **适用边界**：文中多处是 Anthropic 内部/作者个人实践（95% Projects、云端运行数周、Claude 评审更细致等），缺少对照数据；团队引入前应先小范围验证。

## 局限、争议与待验证

- 文章为二手转述且开头角色混淆（“我创建了 Claude Code”），虽附原帖链接，仍未逐条核对原帖；引用具体数字（95%/5%、6 个月、Opus 4.8/5.6 等）时需回查原帖与产品版本。
- “Claude 评审比人更细致并提升可靠性”只有主观陈述，无缺陷率、返工率、评审时长等指标；对高风险改动，文中也提到人工审查与 CODEOWNERS 等防线，不能用本节替代独立验证。
- 与既有 C-094 属同一来源的重复内容；本号此前已多次出现 AITutor 与个人微信推广，本次按技术内容纳入而非广告，但推广与内容边界建议人工留意。

## 关联阅读

- C-094（架构师 2026-12-24 对同一组 Boris 实践的拆解）：本文与其重合，作为重复来源并入，不再新增同义结论。
- C-004（团队使用 Coding Agent 的瓶颈从生成转向持续管理评审、合入与维护）：本文第 9 条提供 Anthropic 内部把评审/PR 跟进自动化的转述样本。
- C-025（Context 只放 AI 推不出来的约束、知识条目要短硬可审计）：本文 PRODUCT/DESIGN/SECURITY 文档与威胁模型是具体落法。
- C-015、C-026（独立验证与独立裁判）：本文 verify Skill 是提升生成者自验能力的实践，不能替代独立闸门。
